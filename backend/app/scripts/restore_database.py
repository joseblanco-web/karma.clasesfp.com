"""Previsualización y restauración controlada de una instantánea, con invalidación de sesiones.

Restauración OFFLINE y verificable de Karma FPGB.

Ejemplos (desde backend/ y con Uvicorn detenido):
  python -m app.scripts.restore_database --from-backup ~/karma-fpgb-backups/copia.db
  python -m app.scripts.restore_database --from-backup ~/karma-fpgb-backups/copia.db --apply --confirm-sha256 HASH_DE_LA_VISTA_PREVIA

El modo normal SOLO muestra una vista previa. Una restauración real exige
--apply y el SHA-256 exacto de la copia. Rechaza bases activas/WAL pendiente,
realiza un rescate previo, invalida las sesiones y audita RESTORE.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF19"""
from __future__ import annotations

import argparse
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from time import time

from app.scripts.backup_database import (
    DEFAULT_DATABASE,
    DEFAULT_OUTPUT_DIRECTORY,
    BackupVerificationError,
    create_backup,
    verify_database,
)

# Restauración compatible ÚNICAMENTE con el esquema actual comprobado.
EXPECTED_ALEMBIC = "c41e1b2a93d7"


class RestoreError(RuntimeError):
    """No se han cumplido las condiciones para restaurar."""


@dataclass(frozen=True)
class RestorePreview:
    """Resultado de las comprobaciones previas que permiten confirmar la copia seleccionada.

    Campos: source, target, source_sha256, source_alembic, target_sha256, target_alembic."""
    source: Path
    target: Path
    source_sha256: str
    source_alembic: str
    target_sha256: str
    target_alembic: str


@dataclass(frozen=True)
class RestoreResult:
    """Resultado de la restauración y referencias a los archivos que intervienen en la recuperación.

    Campos: rescue_path, rescue_sha256, restored_sha256, revoked_sessions, rotated_users."""
    rescue_path: Path
    rescue_sha256: str
    restored_sha256: str
    revoked_sessions: int
    rotated_users: int


def _resolve(path: Path) -> Path:
    """Resuelve la ruta de archivo para las comprobaciones de restauración.

    Devuelve Path."""
    return Path(path).expanduser().resolve()


def _ensure_compatible(info: dict, label: str) -> None:
    """Comprueba la compatibilidad de la copia antes de sustituir la base de destino.

    Entrada: info, label."""
    if info["alembic"] != EXPECTED_ALEMBIC:
        raise RestoreError(
            f"La base {label} tiene Alembic {info['alembic']!r}; "
            f"se requiere {EXPECTED_ALEMBIC!r}. No se restaurará."
        )


def preview_restore(backup: Path, database: Path = DEFAULT_DATABASE) -> RestorePreview:
    """Verifica origen y destino SIN modificar ninguno."""
    source, target = _resolve(backup), _resolve(database)
    if source == target:
        raise RestoreError("La copia de origen y la base de destino no pueden ser la misma")
    # Una copia publicada debe ser un único .db autónomo, sin escrituras WAL externas.
    if any(Path(f"{source}{suffix}").exists() for suffix in ("-wal", "-shm")):
        raise RestoreError("La copia de origen tiene WAL/SHM pendientes; no es un snapshot autónomo")
    try:
        src_info = verify_database(source)
        dst_info = verify_database(target)
    except (BackupVerificationError, OSError, sqlite3.Error) as exc:
        raise RestoreError(str(exc)) from exc
    _ensure_compatible(src_info, "de origen")
    _ensure_compatible(dst_info, "de destino")
    return RestorePreview(
        source=source,
        target=target,
        source_sha256=str(src_info["sha256"]),
        source_alembic=str(src_info["alembic"]),
        target_sha256=str(dst_info["sha256"]),
        target_alembic=str(dst_info["alembic"]),
    )


def _assert_database_stopped(target: Path) -> None:
    """Rechaza WAL/SHM y conexiones reconocidas por fuser en Linux."""
    for suffix in ("-wal", "-shm"):
        sidecar = Path(f"{target}{suffix}")
        if sidecar.exists():
            raise RestoreError(
                f"Existe {sidecar.name}; detén Uvicorn y las otras conexiones "
                "y ejecuta un checkpoint seguro antes de restaurar. "
                "NO borres manualmente los archivos WAL/SHM."
            )
    executable = shutil.which("fuser")
    if executable is None:
        raise RestoreError(
            "No está disponible 'fuser' para comprobar conexiones abiertas. "
            "Instala el paquete psmisc en Ubuntu antes de usar --apply."
        )
    try:
        result = subprocess.run(
            [executable, "-s", str(target)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=8,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RestoreError("No se pudo comprobar el uso de la base de datos") from exc
    if result.returncode == 0:
        raise RestoreError(
            "La base de destino está abierta en algún proceso. "
            "Detén Uvicorn, scripts y conexiones SQLite antes de restaurar."
        )
    if result.returncode != 1:
        raise RestoreError("No se pudo determinar si la base sigue abierta")


def _invalidate_sessions_and_audit(stage: Path, source: Path, source_sha: str) -> tuple[int, int]:
    """En la copia preparada: impide recuperar sesiones antiguas y audita RESTORE.

    Confirma la transacción en esta operación."""
    now = int(time())
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    with closing(sqlite3.connect(stage, timeout=30)) as conn:
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            conn.execute("BEGIN IMMEDIATE")
            revoked = conn.execute(
                "UPDATE user_session "
                "SET revoked_at = CASE WHEN created_at > ? THEN created_at ELSE ? END "
                "WHERE revoked_at IS NULL",
                (now, now),
            ).rowcount
            rotated = conn.execute(
                'UPDATE "user" SET session_version = session_version + 1'
            ).rowcount
            meta = json.dumps({
                "backup_name": source.name,
                "backup_sha256": source_sha,
                "sessions_revoked": revoked,
                "users_session_version_incremented": rotated,
            }, ensure_ascii=False)
            conn.execute(
                "INSERT INTO audit_log "
                "(user_id, action, entity_type, entity_id, created_at, old_values, new_values) "
                "VALUES (NULL, 'RESTORE', 'SYSTEM', NULL, ?, NULL, ?)",
                (stamp, meta),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    return revoked, rotated


def restore_database(
    backup: Path,
    database: Path = DEFAULT_DATABASE,
    rescue_directory: Path = DEFAULT_OUTPUT_DIRECTORY,
    *,
    confirm_sha256: str,
) -> RestoreResult:
    """Restaura solo tras confirmar SHA, rescatar y validar la copia preparada."""
    preview = preview_restore(backup, database)
    if confirm_sha256 != preview.source_sha256:
        raise RestoreError(
            "Confirmación SHA-256 incorrecta. Ejecuta primero la vista previa "
            "y copia el hash exacto de la copia elegida."
        )
    rescue_directory = _resolve(rescue_directory)
    if rescue_directory == preview.target.parent:
        raise RestoreError("El directorio de rescate debe ser distinto del de la base activa")

    _assert_database_stopped(preview.target)
    stage_fd, stage_name = tempfile.mkstemp(
        prefix=".karma-restore-", suffix=".db", dir=preview.target.parent
    )
    os.close(stage_fd)
    stage = Path(stage_name)
    try:
        # Copia en el MISMO filesystem: os.replace será atómico al final.
        shutil.copyfile(preview.source, stage)
        with stage.open("rb") as stream:
            stage_copy_sha = hashlib.file_digest(stream, "sha256").hexdigest()
        if stage_copy_sha != preview.source_sha256:
            raise RestoreError("La copia cambió durante la preparación o se copió mal")
        staged_info = verify_database(stage)
        _ensure_compatible(staged_info, "preparada")

        revoked, rotated = _invalidate_sessions_and_audit(
            stage, preview.source, preview.source_sha256
        )
        staged_info = verify_database(stage)
        _ensure_compatible(staged_info, "preparada")
        if any(Path(f"{stage}{s}").exists() for s in ("-wal", "-shm")):
            raise RestoreError("La copia preparada aún mantiene archivos WAL/SHM")
        os.chmod(stage, 0o600)
        with stage.open("rb") as stream:
            os.fsync(stream.fileno())

        # Asegurar que no cambiaron destino ni origen mientras se preparaba.
        _assert_database_stopped(preview.target)
        if verify_database(preview.target)["sha256"] != preview.target_sha256:
            raise RestoreError("La base activa cambió durante la preparación; cancelado")
        if verify_database(preview.source)["sha256"] != preview.source_sha256:
            raise RestoreError("El archivo de copia cambió durante la preparación; cancelado")

        # Rescate obligatorio antes del reemplazo. Se conserva aunque se falle.
        rescue, rescue_info = create_backup(preview.target, rescue_directory)
        if not rescue.is_file():
            raise RestoreError("No se pudo guardar la copia de rescate")
        _assert_database_stopped(preview.target)
        if verify_database(preview.target)["sha256"] != preview.target_sha256:
            raise RestoreError("La base activa cambió tras crear el rescate; cancelado")

        # Punto de reemplazo: no hay escritura sobre el original hasta aquí.
        os.replace(stage, preview.target)
        directory_fd = os.open(preview.target.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        restored_info = verify_database(preview.target)
        _ensure_compatible(restored_info, "restaurada")
        return RestoreResult(
            rescue_path=rescue,
            rescue_sha256=str(rescue_info["sha256"]),
            restored_sha256=str(restored_info["sha256"]),
            revoked_sessions=revoked,
            rotated_users=rotated,
        )
    finally:
        stage.unlink(missing_ok=True)
        for suffix in ("-wal", "-shm"):
            Path(f"{stage}{suffix}").unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Previsualización y restauración controlada de una instantánea, con invalidación de sesiones.

    Devuelve int."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-backup", required=True, type=Path, help="Copia .db que se desea restaurar")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    parser.add_argument("--rescue-directory", type=Path, default=DEFAULT_OUTPUT_DIRECTORY)
    parser.add_argument("--apply", action="store_true", help="Ejecutar de verdad (por defecto, vista previa)")
    parser.add_argument("--confirm-sha256", help="SHA-256 exacto mostrado en la vista previa")
    args = parser.parse_args(argv)
    if args.apply and not args.confirm_sha256:
        parser.error("--apply requiere --confirm-sha256")
    if not args.apply and args.confirm_sha256:
        parser.error("--confirm-sha256 solo se admite con --apply")
    try:
        preview = preview_restore(args.from_backup, args.database)
        print("=== RESTAURACIÓN KARMA FPGB ===")
        print(f"Copia: {preview.source}")
        print(f"Destino: {preview.target}")
        print(f"Alembic: {preview.source_alembic} (compatible)")
        print(f"SHA-256 DE LA COPIA: {preview.source_sha256}")
        print(f"SHA-256 DESTINO ACTUAL: {preview.target_sha256}")
        if not args.apply:
            print("SIMULACIÓN: no se ha cambiado ningún dato.")
            print("Para ejecutar de verdad, detén Uvicorn y añade:")
            print(f"  --apply --confirm-sha256 {preview.source_sha256}")
            return 0
        result = restore_database(
            args.from_backup,
            args.database,
            args.rescue_directory,
            confirm_sha256=args.confirm_sha256,
        )
        print("RESTAURACIÓN CORRECTA")
        print(f"Copia de rescate: {result.rescue_path}")
        print(f"SHA-256 del rescate: {result.rescue_sha256}")
        print(f"SHA-256 restaurado: {result.restored_sha256}")
        print(f"Sesiones revocadas: {result.revoked_sessions}")
        print(f"Usuarios con versión de sesión incrementada: {result.rotated_users}")
        print("Se ha registrado RESTORE en AuditLog. Todas las sesiones deberán reiniciarse.")
        return 0
    except (RestoreError, BackupVerificationError, OSError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
