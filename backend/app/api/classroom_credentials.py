"""Interfaz HTTP. Emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.

CU10: exportación bajo demanda de las credenciales temporales de un grupo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU10, RF43, BR22, RNF05"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response

from app.api.auth import check_request_origin
from app.api.dependencies import require_roles
from app.models import User
from app.services.classroom_credentials_service import (
    ClassroomCredentialsError,
    ClassroomCredentialsForbidden,
    generate_classroom_credentials,
)

router = APIRouter(prefix="/api/groups", tags=["Credenciales de aula"])


@router.post(
    "/{group_id}/classroom-credentials", summary="Exportar las credenciales de aula",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(check_request_origin)],
    responses={200: {"content": {"text/csv": {}}}},
)
def export_classroom_credentials(
    group_id: int,
    actor: User = Depends(require_roles("ADMINISTRATOR", "TEACHER")),
):
    """ATENCIÓN: invalida las contraseñas anteriores de todo el grupo.

    Entrada: group_id, actor."""
    try:
        csv_text = generate_classroom_credentials(group_id, actor.id)
    except ClassroomCredentialsForbidden as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from None
    except ClassroomCredentialsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    return Response(
        content=csv_text.encode("utf-8-sig"),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="credenciales-grupo-{group_id}.csv"',
            "Cache-Control": "no-store, no-cache, max-age=0, private",
            "Pragma": "no-cache",
            "X-Content-Type-Options": "nosniff",
        },
    )
