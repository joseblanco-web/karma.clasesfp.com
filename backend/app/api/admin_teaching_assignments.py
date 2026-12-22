"""Interfaz HTTP. Asignaciones que delimitan en qué grupos puede operar una cuenta docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU17, RF32, RF33, BR06"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_roles

from app.models import Group, TeachingAssignment, User

from app.schemas.teaching_assignment import (
    TeachingAssignmentCreate,
    TeachingAssignmentListItem,
    TeachingAssignmentRead,
    TeachingAssignmentStatusRequest,
)

from app.services.teaching_assignment_service import (
    ASSIGNMENT_CAN_BE_DELETED,
    create_assignment,
    delete_unused_assignment,
    set_assignment_active,
    AssignmentNotFoundError,
    AssignmentConflictError,
    AssignmentValidationError,
)


router = APIRouter(
    prefix="/api/admin/teaching-assignments",
    tags=["Gestión académica - Asignaciones docentes"],
)


def assignment_http_error(exc: Exception):
    """Traduce el error de dominio al estado HTTP que devuelve la ruta.

    Entrada: exc."""
    if isinstance(exc, AssignmentNotFoundError):
        code = 404
    elif isinstance(exc, AssignmentConflictError):
        code = 409
    elif isinstance(exc, AssignmentValidationError):
        code = 422
    else:
        raise exc

    return HTTPException(
        status_code=code,
        detail=str(exc),
    )


@router.get(
    "", summary="Listar asignaciones docentes",
    response_model=list[TeachingAssignmentListItem],
)
def list_assignments(
    teacher_user_id: int | None = Query(
        default=None, gt=0
    ),
    group_id: int | None = Query(
        default=None, gt=0
    ),
    is_active: bool | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta las asignaciones docentes.

    Entrada: teacher_user_id, group_id, is_active, offset, limit."""

    statement = (
        select(TeachingAssignment, User.first_name, User.last_name, Group.name,
               Group.academic_year, ASSIGNMENT_CAN_BE_DELETED.label("can_delete"))
        .join(User, User.id == TeachingAssignment.teacher_user_id)
        .join(Group, Group.id == TeachingAssignment.group_id)
    )

    if teacher_user_id is not None:
        statement = statement.where(
            TeachingAssignment.teacher_user_id
            == teacher_user_id
        )

    if group_id is not None:
        statement = statement.where(
            TeachingAssignment.group_id == group_id
        )

    if is_active is not None:
        statement = statement.where(
            TeachingAssignment.is_active == is_active
        )

    statement = (
        statement
        .order_by(TeachingAssignment.id)
        .offset(offset)
        .limit(limit)
    )

    return [
        TeachingAssignmentListItem(
            **TeachingAssignmentRead.model_validate(assignment).model_dump(),
            teacher_name=f"{first_name} {last_name}",
            group_name=group_name,
            academic_year=year,
            can_delete=can_delete,
        )
        for assignment, first_name, last_name, group_name, year, can_delete in db.execute(statement)
    ]


@router.get(
    "/{assignment_id}", summary="Consultar una asignación docente",
    response_model=TeachingAssignmentRead,
)
def get_assignment(
    assignment_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta una asignación concreta.

    Entrada: assignment_id."""

    assignment = db.get(
        TeachingAssignment, assignment_id
    )

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail="La asignación no existe",
        )

    return assignment


@router.post(
    "", summary="Crear una asignación docente",
    response_model=TeachingAssignmentRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_assignment_endpoint(
    data: TeachingAssignmentCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Crear una asignación docente.

    Entrada: data."""
    try:
        return create_assignment(
            data=data,
            administrator_id=admin.id,
        )

    except (
        AssignmentConflictError,
        AssignmentValidationError,
    ) as exc:
        raise assignment_http_error(exc) from None


@router.post(
    "/{assignment_id}/activate", summary="Activar una asignación docente",
    response_model=TeachingAssignmentRead,
    dependencies=[Depends(check_request_origin)],
)
def activate_assignment(
    assignment_id: int,
    data: TeachingAssignmentStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Activar una asignación docente.

    Entrada: assignment_id, data."""
    try:
        return set_assignment_active(
            assignment_id=assignment_id,
            active=True,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        AssignmentNotFoundError,
        AssignmentConflictError,
        AssignmentValidationError,
    ) as exc:
        raise assignment_http_error(exc) from None


@router.post(
    "/{assignment_id}/deactivate", summary="Desactivar una asignación docente",
    response_model=TeachingAssignmentRead,
    dependencies=[Depends(check_request_origin)],
)
def deactivate_assignment(
    assignment_id: int,
    data: TeachingAssignmentStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Desactivar una asignación docente.

    Entrada: assignment_id, data."""
    try:
        return set_assignment_active(
            assignment_id=assignment_id,
            active=False,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        AssignmentNotFoundError,
        AssignmentConflictError,
        AssignmentValidationError,
    ) as exc:
        raise assignment_http_error(exc) from None


@router.delete(
    "/{assignment_id}", summary="Eliminar una asignación sin actividad",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(check_request_origin)],
    responses={404: {"description": "Asignación inexistente."}, 409: {"description": "Asignación protegida."}},
)
def delete_assignment(
    assignment_id: int,
    admin: User = Depends(require_roles("ADMINISTRATOR")),
) -> None:
    """Elimina la asignación si el docente no intervino en el historial del grupo."""
    try:
        delete_unused_assignment(assignment_id, admin.id)
    except (AssignmentNotFoundError, AssignmentConflictError) as exc:
        raise assignment_http_error(exc) from None
