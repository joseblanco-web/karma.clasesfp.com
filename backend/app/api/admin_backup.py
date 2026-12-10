"""Interfaz HTTP. Generación y descarga administrativa de una instantánea consistente con registro de auditoría.

CU22: descarga de una instantánea de SQLite desde administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU22, RF46, BR23, RNF19"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app.api.dependencies import require_roles
from app.models import User
from app.services.database_backup_service import BackupError, create_database_backup

router = APIRouter(prefix="/api/admin", tags=["Administración - Copias de seguridad"])


@router.get("/backup/download", summary="Descargar la copia de seguridad", responses={200: {"content": {"application/octet-stream": {}}}})
def download_backup(admin: User = Depends(require_roles("ADMINISTRATOR"))):
    """Descargar la copia de seguridad."""
    try:
        backup_path, temporary_dir = create_database_backup(admin.id)
    except BackupError:
        raise HTTPException(status_code=503, detail="No se ha podido preparar la copia") from None
    filename = datetime.now(timezone.utc).strftime("karma-fpgb-%Y%m%dT%H%M%SZ.sqlite3")
    return FileResponse(
        path=backup_path,
        media_type="application/octet-stream",
        filename=filename,
        background=BackgroundTask(temporary_dir.cleanup),
        headers={
            "Cache-Control": "no-store, no-cache, private, max-age=0",
            "Pragma": "no-cache",
            "X-Content-Type-Options": "nosniff",
        },
    )
