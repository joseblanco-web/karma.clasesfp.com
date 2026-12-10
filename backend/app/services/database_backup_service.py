"""Generación y descarga administrativa de una instantánea consistente con registro de auditoría.

CU22: copia coherente de SQLite sin copiar el archivo .db en caliente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU22, RF46, BR23, RNF19"""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import tempfile

from app.db.session import DB_PATH, SessionLocal
from app.models import AuditLog


class BackupError(Exception):
    """Error de dominio que interrumpe la operación de generación y descarga administrativa de una instantánea consistente con registro de auditoría."""
    pass


def _audit(actor_id: int, action: str, details: dict) -> None:
    """Registra en la auditoría la operación de copia de seguridad.

    Entrada: actor_id, action, details.
    Confirma la transacción en esta operación."""
    with SessionLocal() as db:
        db.add(AuditLog(
            user_id=actor_id,
            action=action,
            entity_type="SYSTEM",
            entity_id=None,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=None,
            new_values=details,
        ))
        db.commit()


def create_database_backup(actor_id: int) -> tuple[Path, tempfile.TemporaryDirectory]:
    """Devuelve una instantánea validada y el directorio temporal que se debe limpiar.

    La copia es una instantánea tomada antes de registrar BACKUP_SUCCESS.
    """
    folder = tempfile.TemporaryDirectory(prefix="karma-backup-")
    target = Path(folder.name) / "karma-fpgb.sqlite3"
    source = None
    try:
        source = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=5)
        with sqlite3.connect(str(target)) as destination:
            source.backup(destination)
        with sqlite3.connect(str(target)) as check:
            integrity = check.execute("PRAGMA integrity_check").fetchone()
            if integrity is None or integrity[0] != "ok":
                raise BackupError("La copia no supera la comprobación de integridad")
        _audit(actor_id, "BACKUP_SUCCESS", {"integrity_check": "ok", "bytes": target.stat().st_size})
        return target, folder
    except Exception as exc:
        folder.cleanup()
        try:
            _audit(actor_id, "BACKUP_FAILURE", {"error_type": type(exc).__name__})
        except Exception:
            pass
        raise BackupError("No se ha podido generar la copia de seguridad") from exc
    finally:
        if source is not None:
            source.close()
