"""Creación y verificación de una copia de SQLite desde la línea de comandos.

Copia y verificación de la base SQLite de Karma FPGB.

Uso:
  python -m app.scripts.backup_database
  python -m app.scripts.backup_database --verify /ruta/copia.db
  python -m app.scripts.backup_database --database /ruta/origen.db --output-directory /ruta/copias

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU22, RF46, RNF19, BR23"""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import os
import secrets
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE = BACKEND_DIR / "karma_fpgb.db"
DEFAULT_OUTPUT_DIRECTORY = Path.home() / "karma-fpgb-backups"

EXPECTED_TABLES = frozenset({
    "alembic_version", "user", "student", "group", "enrollment",
    "teaching_assignment", "karma_behavior", "karma_transaction",
    "karma_level", "system_settings", "audit_log", "user_session",
})
MINIMUM_TRIGGERS = 27


class BackupVerificationError(RuntimeError):
    """La base no supera las comprobaciones requeridas."""


def verify_database(path: Path) -> dict[str, str | int]:
    """Verifica integridad, relaciones y esquema de una copia cerrada."""
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise BackupVerificationError(f"No existe el archivo: {path}")

    try:
        # mode=ro evita que una ruta incorrecta cree una base vacía.
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=15)) as db:
            integrity = db.execute("PRAGMA integrity_check").fetchone()
            if integrity is None or integrity[0] != "ok":
                raise BackupVerificationError("PRAGMA integrity_check no devuelve 'ok'")

            violations = db.execute("PRAGMA foreign_key_check").fetchall()
            if violations:
                raise BackupVerificationError(
                    f"Se han encontrado {len(violations)} violaciones de claves foráneas"
                )

            tables = {
                row[0] for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
            missing = EXPECTED_TABLES - tables
            if missing:
                raise BackupVerificationError(
                    "Faltan tablas de Karma FPGB: " + ", ".join(sorted(missing))
                )

            trigger_count = db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
            ).fetchone()[0]
            if trigger_count < MINIMUM_TRIGGERS:
                raise BackupVerificationError(
                    f"Faltan triggers: {trigger_count} < {MINIMUM_TRIGGERS}"
                )

            revisions = [row[0] for row in db.execute(
                "SELECT version_num FROM alembic_version"
            )]
            if not revisions:
                raise BackupVerificationError("No consta ninguna revisión Alembic")

            # Verificar SHA-256 del archivo una vez cerrada la conexión.
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        return {
            "integrity": "ok",
            "foreign_key_violations": 0,
            "tables": len(tables - {"sqlite_sequence"}),
            "triggers": trigger_count,
            "alembic": ",".join(revisions),
            "sha256": digest,
            "bytes": path.stat().st_size,
        }
    except sqlite3.DatabaseError as exc:
        raise BackupVerificationError(f"Archivo SQLite inválido: {exc}") from exc


def create_backup(
    database: Path = DEFAULT_DATABASE,
    output_directory: Path = DEFAULT_OUTPUT_DIRECTORY,
) -> tuple[Path, dict[str, str | int]]:
    """Copia WAL-compatible, verifica y publica de forma atómica."""
    database = Path(database).expanduser().resolve()
    output_directory = Path(output_directory).expanduser().resolve()

    if not database.is_file():
        raise BackupVerificationError(f"No existe la base de origen: {database}")

    # Rechazar inmediatamente un archivo que no sea la base del proyecto.
    verify_database(database)

    output_directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    output_name = (
        f"karma-fpgb-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-"
        f"{secrets.token_hex(4)}.db"
    )
    destination = output_directory / output_name
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".karma-backup-", suffix=".tmp", dir=output_directory
    )
    os.close(descriptor)
    temporary = Path(temporary_name)

    try:
        with closing(sqlite3.connect(
            database.as_uri() + "?mode=ro", uri=True, timeout=30
        )) as source:
            with closing(sqlite3.connect(temporary, timeout=30)) as target:
                # SQLite backup() captura una instantánea coherente, incluido WAL.
                source.backup(target, pages=256, sleep=0.05)

        info = verify_database(temporary)
        os.chmod(temporary, 0o600)
        os.replace(temporary, destination)
        return destination, info
    finally:
        # Si falla una comprobación, nunca queda una copia publicada a medias.
        temporary.unlink(missing_ok=True)
        for suffix in ("-wal", "-shm"):
            Path(f"{temporary}{suffix}").unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Creación y verificación de una copia de SQLite desde la línea de comandos.

    Devuelve int."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    parser.add_argument(
        "--output-directory", type=Path, default=DEFAULT_OUTPUT_DIRECTORY
    )
    parser.add_argument("--verify", metavar="ARCHIVO", type=Path)
    args = parser.parse_args(argv)

    try:
        if args.verify:
            path = args.verify.expanduser().resolve()
            info = verify_database(path)
            print(f"Copia verificada: {path}")
        else:
            path, info = create_backup(args.database, args.output_directory)
            print(f"Copia creada y verificada: {path}")
        print(f"Integridad: {info['integrity']}")
        print(f"Errores de claves foráneas: {info['foreign_key_violations']}")
        print(f"Tablas: {info['tables']} | Triggers: {info['triggers']}")
        print(f"Alembic: {info['alembic']}")
        print(f"Tamaño: {info['bytes']} bytes")
        print(f"SHA-256: {info['sha256']}")
        return 0
    except (BackupVerificationError, OSError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
