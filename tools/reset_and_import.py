"""Reinicializa los datos de Karma FPGB a partir de un Excel.

Ejecutar desde la raíz con el entorno del backend activado:
    python -m pip install openpyxl==3.1.5
    python tools/reset_and_import.py --file datos.xlsx --dry-run

La simulación ensaya el reseteo sobre una copia temporal de la base indicada.
La columna opcional idprofe vincula las hojas Professorat y Grups. Debe estar
en ambas hojas. La celda puede quedar vacía en los grupos sin docente.
Sin esa columna, se asignan automáticamente un único docente y un único grupo.
El modo --execute exige --confirm RESET-KARMA. Detén Uvicorn y cualquier otro
proceso que pueda escribir en esa base antes de ejecutar el reseteo.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.db.session import DB_PATH
from app.models import Enrollment, Group, KarmaBehavior, Student, TeachingAssignment, User
from app.security.passwords import hash_password

HEADERS = {
    "Estudiants": ("nia", "nom", "cognoms", "email", "password"),
    "Professorat": ("Nom", "Cognoms", "Correu", "Password"),
    "Grups": ("id", "Nom", "Curs acadèmic"),
    "Matricules": ("grup", "nia", "alies", "karma"),
    "Comportaments": ("conducta", "tipus", "punts", "actiu"),
}
DELETE_ORDER = (
    "karma_transaction", "audit_log", "user_session", "teaching_assignment",
    "enrollment", "student", "karma_behavior", "group",
)
KEEP_TABLES = {"system_settings", "karma_level", "user"}
SHEET_ALIASES = {"Comportaments": ("Conductas", "Asignaciones")}
TEACHER_ID_SHEETS = {"Professorat", "Grups"}
YEAR = re.compile(r"^(\d{4})-(\d{4})$")
ALIAS = re.compile(r"^[A-Za-z0-9]{3,20}$")
EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def clean(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return str(int(value)) if value.is_integer() else str(value)
    return str(value).strip()


def load_excel(path: Path):
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("Instala openpyxl: pip install openpyxl") from exc
    wb = load_workbook(path, read_only=True, data_only=False)
    try:
        errors = []
        data = {}
        sheets_with_teacher_id = set()
        for name, header in HEADERS.items():
            candidates = (name, *SHEET_ALIASES.get(name, ()))
            found = [candidate for candidate in candidates if candidate in wb.sheetnames]
            if len(found) != 1:
                errors.append(f"Debe haber una sola hoja de {name}: {' o '.join(candidates)}")
                continue
            sheet = found[0]
            rows = wb[sheet].iter_rows()
            header_cells = next(rows, ())
            actual = tuple(clean(cell.value) for cell in header_cells)
            if name in TEACHER_ID_SHEETS and "idprofe" in actual:
                header = (*header, "idprofe")
                sheets_with_teacher_id.add(name)
            if set(actual) != set(header) or len(actual) != len(header):
                errors.append(f"{sheet}: encabezados incorrectos. Se esperan {header}")
                continue
            records = []
            for row_number, cells in enumerate(rows, start=2):
                if any(cell.data_type == "f" for cell in cells):
                    errors.append(f"{sheet}, fila {row_number}: no se admiten fórmulas")
                    continue
                values = tuple(clean(cell.value) for cell in cells)
                if not any(values):
                    continue
                if any(values[len(header):]):
                    errors.append(f"{sheet}, fila {row_number}: columnas adicionales")
                    continue
                record = dict(zip(actual, values))
                record["__fila"] = row_number
                records.append(record)
            data[name] = records
        if sheets_with_teacher_id and sheets_with_teacher_id != TEACHER_ID_SHEETS:
            errors.append("La columna idprofe debe aparecer tanto en Professorat como en Grups.")
        return data, errors
    finally:
        wb.close()


def normalize_aliases(records):
    """Elimina espacios, tildes y adornos de los alias procedentes del Excel."""
    changed = 0
    for record in records:
        original = record["alies"]
        alias = "".join(
            char for char in unicodedata.normalize("NFD", original)
            if not char.isspace()
            and unicodedata.category(char) not in {"Mn", "So", "Sk"}
            and char != "\u200d"
        )
        if alias != original:
            record["alies"] = alias
            changed += 1
    return changed


def validate(data):
    errors = []
    for sheet in HEADERS:
        if sheet in data and not data[sheet]:
            errors.append(f"{sheet}: la hoja no puede estar vacía")
    seen_emails, seen_nias, seen_groups, seen_enroll, seen_alias, seen_beh = (set() for _ in range(6))
    groups, students = {}, set()
    def error(sheet, rec, message):
        errors.append(f"{sheet}, fila {rec['__fila']}: {message}")
    for rec in data.get("Grups", []):
        key, name, year = rec["id"], rec["Nom"], rec["Curs acadèmic"]
        match = YEAR.fullmatch(year)
        if not re.fullmatch(r"[0-9]+", key) or int(key) < 1 or key in groups:
            error("Grups", rec, "ID no válido o duplicado")
        if not name or name != name.upper() or len(name) > 100:
            error("Grups", rec, "Nombre obligatorio en mayúsculas (máximo 100)")
        if not match or int(match.group(2)) != int(match.group(1)) + 1:
            error("Grups", rec, "Curso académico no válido (AAAA-AAAA)")
        if (name.lower(), year) in seen_groups:
            error("Grups", rec, "nombre y curso duplicados")
        seen_groups.add((name.lower(), year))
        groups[key] = rec
    for sheet, fields in (("Estudiants", ("nom", "cognoms", "email", "password")),
                          ("Professorat", ("Nom", "Cognoms", "Correu", "Password"))):
        for rec in data.get(sheet, []):
            for field in fields:
                if not rec[field]:
                    error(sheet, rec, f"campo obligatorio vacío: {field}")
            email = rec["email"] if sheet == "Estudiants" else rec["Correu"]
            email = email.lower()
            if not EMAIL.fullmatch(email) or len(email) > 254:
                error(sheet, rec, "correo incorrecto")
            if email in seen_emails:
                error(sheet, rec, "correo duplicado")
            seen_emails.add(email)
            first = rec["nom"] if sheet == "Estudiants" else rec["Nom"]
            last = rec["cognoms"] if sheet == "Estudiants" else rec["Cognoms"]
            if len(first) > 100 or len(last) > 150:
                error(sheet, rec, "nombre o apellidos demasiado largos")
            password = rec["password"] if sheet == "Estudiants" else rec["Password"]
            if len(password) < 12:
                error(sheet, rec, "contraseña inicial de menos de 12 caracteres")
            if sheet == "Estudiants":
                nia = rec["nia"]
                if not nia or len(nia) > 30 or not re.fullmatch(r"[0-9]+", nia):
                    error(sheet, rec, "NIA no válido")
                if nia in seen_nias:
                    error(sheet, rec, "NIA duplicado")
                seen_nias.add(nia)
                students.add(nia)
    for rec in data.get("Matricules", []):
        group, nia, alias = rec["grup"], rec["nia"], rec["alies"]
        if group not in groups:
            error("Matricules", rec, "grupo inexistente")
        if nia not in students:
            error("Matricules", rec, "NIA inexistente")
        if not ALIAS.fullmatch(alias):
            error("Matricules", rec, "alias: de 3 a 20 caracteres alfanuméricos ASCII")
        if (group, nia) in seen_enroll:
            error("Matricules", rec, "matrícula duplicada")
        if (group, alias.lower()) in seen_alias:
            error("Matricules", rec, "alias duplicado dentro del grupo")
        seen_enroll.add((group, nia))
        seen_alias.add((group, alias.lower()))
        try:
            if int(rec["karma"]) < 0:
                raise ValueError
        except ValueError:
            error("Matricules", rec, "karma debe ser un entero no negativo")
    for rec in data.get("Comportaments", []):
        name, typ = rec["conducta"], rec["tipus"]
        if not name or len(name) > 150:
            error("Comportaments", rec, "conducta vacía o demasiado larga")
        if name.lower() in seen_beh:
            error("Comportaments", rec, "conducta duplicada")
        seen_beh.add(name.lower())
        try:
            points = int(rec["punts"])
            if (typ == "POSITIVE" and points <= 0) or (typ == "NEGATIVE" and points >= 0):
                raise ValueError
            if typ not in ("POSITIVE", "NEGATIVE"):
                raise ValueError
        except ValueError:
            error("Comportaments", rec, "tipo y puntos incompatibles")
        if rec["actiu"].upper() not in ("SI", "NO"):
            error("Comportaments", rec, "actiu solo admite SI o NO")
    return errors


def sqlite_backup(source: Path, target: Path):
    with closing(sqlite3.connect(f"{source.resolve().as_uri()}?mode=ro", uri=True)) as inp:
        with closing(sqlite3.connect(target)) as out:
            inp.backup(out)


def inspect_schema(path: Path):
    with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as conn:
        existing = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required = set(DELETE_ORDER) | KEEP_TABLES
        if not required.issubset(existing):
            raise RuntimeError(f"Faltan tablas: {sorted(required - existing)}")
        for model in (Group, Enrollment, KarmaBehavior, Student, TeachingAssignment, User):
            table = model.__table__
            columns = {
                row[0] for row in conn.execute(
                    "SELECT name FROM pragma_table_info(?)", (table.name,)
                )
            }
            missing = set(table.columns.keys()) - columns
            if missing:
                raise RuntimeError(f"Faltan columnas en {table.name}: {sorted(missing)}")
        # Evita efectos en tablas que el reseteo debe conservar.
        replaced = set(DELETE_ORDER) | {"user"}
        for table in sorted(existing - replaced):
            for fk in conn.execute("SELECT * FROM pragma_foreign_key_list(?)", (table,)):
                if fk[2].casefold() in replaced and fk[6] in {"CASCADE", "SET NULL", "SET DEFAULT"}:
                    raise RuntimeError(
                        f"{table} depende de {fk[2]} con ON DELETE {fk[6]}"
                    )
        admins = conn.execute("SELECT COUNT(*) FROM user WHERE role='ADMINISTRATOR' AND is_active=1").fetchone()[0]
        if admins < 1:
            raise RuntimeError("Debe existir al menos un administrador activo")


# Disparadores de protección que se suspenden en la copia temporal.
RESET_DELETE_GUARDS = {
    "trg_user_no_delete", "trg_student_no_delete", "trg_group_no_delete",
    "trg_enrollment_no_delete", "trg_teaching_assignment_no_delete",
    "trg_karma_behavior_no_delete", "trg_karma_transaction_no_delete",
    "trg_audit_log_no_delete",
}


def plan_teaching_assignments(data):
    teachers = data["Professorat"]
    groups = data["Grups"]
    if "idprofe" not in teachers[0]:
        if len(teachers) == len(groups) == 1:
            return {groups[0]["id"]: teachers[0]["Correu"].lower()}, []
        return {}, []

    errors = []
    emails_by_id = {}
    for teacher in teachers:
        teacher_id = teacher["idprofe"]
        row = teacher["__fila"]
        if not teacher_id:
            errors.append(f"Professorat, fila {row}: idprofe obligatorio")
        elif teacher_id in emails_by_id:
            errors.append(f"Professorat, fila {row}: idprofe duplicado")
        else:
            emails_by_id[teacher_id] = teacher["Correu"].lower()

    assignments = {}
    for group in groups:
        teacher_id = group["idprofe"]
        if not teacher_id:
            continue
        if teacher_id not in emails_by_id:
            errors.append(f"Grups, fila {group['__fila']}: idprofe no existe en Professorat")
        else:
            assignments[group["id"]] = emails_by_id[teacher_id]
    return assignments, errors


def populate(stage: Path, data, assignments):
    engine = create_engine(URL.create("sqlite", database=str(stage)), hide_parameters=True)
    @event.listens_for(engine, "connect")
    def fk_on(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
    try:
        # Los disparadores que impiden borrados se retiran solo en la copia temporal.
        # Se conserva el SQL original.
        with closing(sqlite3.connect(stage)) as raw:
            guards = dict(raw.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='trigger' "
                "AND name IN (" + ",".join("?" for _ in RESET_DELETE_GUARDS) + ")",
                tuple(sorted(RESET_DELETE_GUARDS)),
            ).fetchall())
        missing = RESET_DELETE_GUARDS - guards.keys()
        if missing:
            raise RuntimeError(f"Faltan disparadores de protección: {sorted(missing)}")
        with Session(engine) as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            # La base activa se conserva hasta que se valida la copia temporal.
            for name in sorted(guards):
                db.execute(text(f'DROP TRIGGER "{name}"'))
            for table in DELETE_ORDER:
                db.execute(text(f'DELETE FROM "{table}"'))
            db.execute(text("DELETE FROM user WHERE role <> 'ADMINISTRATOR'"))
            db.flush()
            # Restaurar las protecciones antes de insertar los datos nuevos.
            for name in sorted(guards):
                db.execute(text(guards[name]))
            groups = {}
            for r in data["Grups"]:
                group = Group(name=r["Nom"], academic_year=r["Curs acadèmic"], is_active=True)
                db.add(group)
                db.flush()
                groups[r["id"]] = group.id
            students = {}
            for r in data["Estudiants"]:
                user = User(email=r["email"].lower(), first_name=r["nom"], last_name=r["cognoms"],
                            password_hash=hash_password(r["password"]), role="STUDENT",
                            is_active=True, must_change_password=True)
                db.add(user)
                db.flush()
                student = Student(first_name=r["nom"], last_name=r["cognoms"], nia=r["nia"], user_id=user.id)
                db.add(student)
                db.flush()
                students[r["nia"]] = student.id
            teachers = {}
            for r in data["Professorat"]:
                teacher = User(
                    email=r["Correu"].lower(), first_name=r["Nom"], last_name=r["Cognoms"],
                    password_hash=hash_password(r["Password"]), role="TEACHER",
                    is_active=True, must_change_password=True,
                )
                db.add(teacher)
                teachers[teacher.email] = teacher
            for group_id, teacher_email in assignments.items():
                db.add(TeachingAssignment(
                    teacher=teachers[teacher_email], group_id=groups[group_id], is_active=True,
                ))
            db.flush()
            for r in data["Matricules"]:
                db.add(Enrollment(group_id=groups[r["grup"]], student_id=students[r["nia"]],
                                  alias=r["alies"], initial_karma=int(r["karma"]), is_active=True))
            for r in data["Comportaments"]:
                db.add(KarmaBehavior(name=r["conducta"], type=r["tipus"], points=int(r["punts"]),
                                     is_active=r["actiu"].upper() == "SI"))
            db.flush()
            db.commit()
        with closing(sqlite3.connect(stage)) as conn:
            check = conn.execute("PRAGMA integrity_check").fetchone()[0]
            foreign = conn.execute("PRAGMA foreign_key_check").fetchall()
            installed = {r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )}
            if check != "ok" or foreign or not RESET_DELETE_GUARDS.issubset(installed):
                raise RuntimeError(
                    f"Comprobación de integridad fallida: {check}; FK: {foreign[:3]}; "
                    f"disparadores ausentes: {sorted(RESET_DELETE_GUARDS - installed)}"
                )
            counts = {
                "student": len(data["Estudiants"]),
                "group": len(data["Grups"]),
                "enrollment": len(data["Matricules"]),
                "karma_behavior": len(data["Comportaments"]),
                "teaching_assignment": len(assignments),
                "karma_transaction": 0,
                "user_session": 0,
            }
            for table, expected in counts.items():
                actual = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                if actual != expected:
                    raise RuntimeError(f"Recuento no válido {table}: {actual} != {expected}")
    finally:
        engine.dispose()


def verify_installed(path: Path, data, assignments):
    """Comprueba los datos y la integridad de la base indicada."""
    with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as conn:
        expected = {
            "student": len(data["Estudiants"]),
            "group": len(data["Grups"]),
            "enrollment": len(data["Matricules"]),
            "karma_behavior": len(data["Comportaments"]),
            "teaching_assignment": len(assignments),
            "karma_transaction": 0,
            "user_session": 0,
            "audit_log": 0,
        }
        for table, count in expected.items():
            actual = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            if actual != count:
                raise RuntimeError(
                    f"BD final incorrecta, {table}: {actual} != {count}"
                )
        expected_assignments = {
            (assignments[group["id"]], group["Nom"], group["Curs acadèmic"])
            for group in data["Grups"] if group["id"] in assignments
        }
        active_assignments = set(conn.execute(
            """
            SELECT teacher.email, classroom.name, classroom.academic_year
            FROM teaching_assignment AS assignment
            JOIN user AS teacher ON teacher.id = assignment.teacher_user_id
            JOIN "group" AS classroom ON classroom.id = assignment.group_id
            WHERE assignment.is_active = 1
              AND teacher.is_active = 1 AND teacher.role = 'TEACHER'
              AND classroom.is_active = 1
            """
        ))
        if active_assignments != expected_assignments:
            raise RuntimeError("Las asignaciones docentes activas no coinciden con la carga prevista")
        admins = conn.execute(
            "SELECT COUNT(*) FROM user WHERE role='ADMINISTRATOR' AND is_active=1"
        ).fetchone()[0]
        if admins < 1:
            raise RuntimeError("La base no conserva ningún administrador activo")
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("PRAGMA integrity_check ha fallado en la base")
        if conn.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("Claves foráneas incorrectas")
        found = {
            row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            )
        }
        if not RESET_DELETE_GUARDS.issubset(found):
            raise RuntimeError("Faltan disparadores de protección en la base")
        print("VERIFICACIÓN DE LA BASE:")
        for table, count in expected.items():
            print(f"  {table}: {count}")
        print(f"  administradores activos: {admins}")
        print("  integridad, claves foráneas y disparadores: OK")


def install_sqlite(stage: Path, target: Path):
    """Copia mediante la API de SQLite, que gestiona los diarios WAL del destino."""
    with closing(sqlite3.connect(stage)) as source:
        with closing(sqlite3.connect(target)) as destination:
            source.backup(destination)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--confirm", default="")
    parser.add_argument(
        "--normalizar-alias", action="store_true",
        help="Elimina espacios, tildes y adornos de los alias antes de comprobarlos",
    )
    parser.add_argument("--database", type=Path, default=DB_PATH,
                        help="Archivo SQLite de destino. Por defecto, la base del backend")
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error("No se encuentra el Excel indicado")
    data, errors = load_excel(args.file)
    if args.normalizar_alias:
        changed = normalize_aliases(data.get("Matricules", []))
        print(f"Alias normalizados: {changed}")
    errors.extend(validate(data))
    if not errors:
        assignments, errors = plan_teaching_assignments(data)
    if errors:
        print("VALIDACIÓN FALLIDA:")
        for err in errors:
            print(" -", err)
        return 1
    for sheet in HEADERS:
        print(f"{sheet}: {len(data[sheet])} registros validados")
    print(f"Asignaciones docentes previstas: {len(assignments)}")
    if args.execute and args.confirm != "RESET-KARMA":
        parser.error("Para --execute se requiere --confirm RESET-KARMA")
    target_db = args.database.expanduser().resolve()
    live_db = DB_PATH.resolve()
    if not target_db.is_file() or target_db.stat().st_size == 0:
        parser.error("La base de destino no existe o está vacía")
    # Bloquea el reseteo de la base del backend si su servicio está activo.
    if args.execute and target_db == live_db and shutil.which("systemctl"):
        check = subprocess.run(["systemctl", "is-active", "--quiet", "karma-fpgb"], capture_output=True)
        if check.returncode == 0:
            parser.error("Detén primero el servicio: sudo systemctl stop karma-fpgb")
    inspect_schema(target_db)
    # El Excel no puede reutilizar una cuenta administradora.
    with closing(sqlite3.connect(f"{target_db.as_uri()}?mode=ro", uri=True)) as con:
        admin_emails = {r[0].lower() for r in con.execute(
            "SELECT email FROM user WHERE role='ADMINISTRATOR'"
        )}
    imported = {r["email"].lower() for r in data["Estudiants"]} | {
        r["Correu"].lower() for r in data["Professorat"]
    }
    if admin_emails & imported:
        parser.error("El Excel contiene un correo reservado a una cuenta administradora")
    with tempfile.TemporaryDirectory(prefix="karma_reset_") as folder:
        stage = Path(folder) / "preparada.db"
        if args.dry_run:
            sqlite_backup(target_db, stage)
            populate(stage, data, assignments)
            verify_installed(stage, data, assignments)
            print("Simulación completada sin modificar la base de destino.")
            return 0

        private_dir = target_db.parent / "private_backups"
        private_dir.mkdir(mode=0o700, exist_ok=True)
        os.chmod(private_dir, 0o700)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        fd, backup_name = tempfile.mkstemp(
            prefix=f"karma_fpgb_before_reset_{stamp}_", suffix=".db", dir=private_dir
        )
        os.close(fd)
        backup = Path(backup_name)
        sqlite_backup(target_db, backup)
        print(f"Copia de seguridad: {backup}")

        sqlite_backup(backup, stage)
        populate(stage, data, assignments)
        verify_installed(stage, data, assignments)
        # La API de copia de SQLite gestiona los archivos WAL de destino.
        install_sqlite(stage, target_db)
        try:
            verify_installed(target_db, data, assignments)
        except Exception:
            print("Falló la verificación final. Restaurando la copia…", file=sys.stderr)
            install_sqlite(backup, target_db)
            raise
        print("Reinicialización completada y verificada en la base de destino.")
        return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc.__class__.__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
