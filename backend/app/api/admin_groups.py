"""Interfaz HTTP. Identidad del grupo, curso académico y estado operativo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU15, RF04, BR02"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    Path,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_roles

from app.models import Group, User
from app.schemas.group import GroupCreate, GroupListItem, GroupRead, GroupUpdate

from app.services.group_service import (
    GROUP_CAN_BE_DELETED,
    create_group,
    delete_empty_group,
    GroupNotFoundError,
    update_group,
    set_group_active,
    GroupConflictError,
    GroupConfigurationError,
)


router = APIRouter(
    prefix="/api/admin/groups",
    tags=["Gestión académica - Grupos"],
)


@router.get(
    "", summary="Listar grupos",
    response_model=list[GroupListItem],
)
def list_groups(
    academic_year: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta los grupos académicos.

    Entrada: academic_year, offset, limit."""

    statement = select(Group, GROUP_CAN_BE_DELETED.label("can_delete"))

    if academic_year is not None:
        statement = statement.where(
            Group.academic_year == academic_year
        )

    statement = (
        statement
        .order_by(Group.academic_year, Group.name)
        .offset(offset)
        .limit(limit)
    )

    return [
        GroupListItem(**GroupRead.model_validate(group).model_dump(), can_delete=can_delete)
        for group, can_delete in db.execute(statement)
    ]


@router.post(
    "", summary="Crear un grupo",
    response_model=GroupRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_group_endpoint(
    data: GroupCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Crea un grupo académico.

    Entrada: data."""

    try:
        return create_group(
            data=data,
            administrator_id=admin.id,
        )

    except GroupConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None

    except GroupConfigurationError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from None


@router.patch(
    "/{group_id}", summary="Modificar un grupo",
    response_model=GroupRead,
    dependencies=[Depends(check_request_origin)],
)
def update_group_endpoint(
    data: GroupUpdate,
    group_id: int = Path(gt=0),
    admin: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Cambia el nombre del grupo y conserva el curso y sus relaciones.

    Entrada: data, group_id."""
    try:
        return update_group(group_id, data, admin.id)
    except GroupConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None


from pydantic import BaseModel, ConfigDict


class GroupStateRequest(BaseModel):
    """Estado de grupo que el administrador espera encontrar al activar o desactivar.

    Campos: expected_active."""
    model_config = ConfigDict(extra="forbid")
    expected_active: bool


@router.post(
    "/{group_id}/activate", summary="Activar un grupo",
    response_model=GroupRead,
    dependencies=[Depends(check_request_origin)],
)
def activate_group_endpoint(
    data: GroupStateRequest,
    group_id: int = Path(gt=0),
    admin: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Activar un grupo.

    Entrada: data, group_id."""
    try:
        return set_group_active(group_id, True, data.expected_active, admin.id)
    except GroupConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None


@router.post(
    "/{group_id}/deactivate", summary="Desactivar un grupo",
    response_model=GroupRead,
    dependencies=[Depends(check_request_origin)],
)
def deactivate_group_endpoint(
    data: GroupStateRequest,
    group_id: int = Path(gt=0),
    admin: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Desactivar un grupo.

    Entrada: data, group_id."""
    try:
        return set_group_active(group_id, False, data.expected_active, admin.id)
    except GroupConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None


@router.delete(
    "/{group_id}", summary="Eliminar un grupo sin vínculos",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(check_request_origin)],
    responses={
        404: {"description": "El grupo no existe."},
        409: {"description": "El grupo no se puede borrar."},
    },
)
def delete_group_endpoint(
    group_id: int = Path(gt=0),
    admin: User = Depends(require_roles("ADMINISTRATOR")),
) -> None:
    """Elimina un grupo sin matrículas ni asignaciones docentes."""
    try:
        delete_empty_group(group_id, admin.id)
    except GroupNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except GroupConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
