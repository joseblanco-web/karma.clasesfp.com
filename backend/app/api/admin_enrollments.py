"""Interfaz HTTP. Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_roles

from app.models import Enrollment, User
from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentRead,
)
from app.services.enrollment_service import (
    create_enrollment,
    EnrollmentConflictError,
    EnrollmentValidationError,
)

from app.schemas.enrollment import (
    EnrollmentUpdateRequest,
    EnrollmentStatusRequest,
)

from app.services.enrollment_management import (
    update_enrollment_alias,
    set_enrollment_active,
    EnrollmentNotFoundError,
)


router = APIRouter(
    prefix="/api/admin/enrollments",
    tags=["Gestión académica - Matrículas"],
)


@router.get(
    "", summary="Listar matrículas",
    response_model=list[EnrollmentRead],
)
def list_enrollments(
    group_id: int | None = Query(default=None, gt=0),
    student_id: int | None = Query(default=None, gt=0),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Lista matrículas con filtros opcionales.

    Entrada: group_id, student_id, offset, limit."""

    statement = select(Enrollment)

    if group_id is not None:
        statement = statement.where(
            Enrollment.group_id == group_id
        )

    if student_id is not None:
        statement = statement.where(
            Enrollment.student_id == student_id
        )

    statement = (
        statement
        .order_by(Enrollment.id)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get(
    "/{enrollment_id}", summary="Consultar una matrícula",
    response_model=EnrollmentRead,
)
def get_enrollment(
    enrollment_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta una matrícula por su identificador.

    Entrada: enrollment_id."""

    enrollment = db.get(
        Enrollment,
        enrollment_id,
    )

    if enrollment is None:
        raise HTTPException(
            status_code=404,
            detail="La matrícula no existe",
        )

    return enrollment


@router.post(
    "", summary="Crear una matrícula",
    response_model=EnrollmentRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_enrollment_endpoint(
    data: EnrollmentCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Matricula un estudiante en un grupo.

    Entrada: data."""

    try:
        return create_enrollment(
            data=data,
            administrator_id=admin.id,
        )

    except EnrollmentConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None

    except EnrollmentValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


def enrollment_management_error(
    exc: Exception,
) -> HTTPException:

    """Traduce el error de dominio al estado HTTP que devuelve la ruta.

    Entrada: exc.
    Devuelve HTTPException."""
    if isinstance(exc, EnrollmentNotFoundError):
        return HTTPException(
            status_code=404,
            detail=str(exc),
        )

    if isinstance(exc, EnrollmentConflictError):
        return HTTPException(
            status_code=409,
            detail=str(exc),
        )

    raise exc


@router.patch(
    "/{enrollment_id}", summary="Modificar una matrícula",
    response_model=EnrollmentRead,
    dependencies=[Depends(check_request_origin)],
)
def update_enrollment_endpoint(
    enrollment_id: int,
    data: EnrollmentUpdateRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Modificar una matrícula.

    Entrada: enrollment_id, data."""
    try:
        return update_enrollment_alias(
            enrollment_id=enrollment_id,
            data=data,
            administrator_id=admin.id,
        )

    except (
        EnrollmentNotFoundError,
        EnrollmentConflictError,
    ) as exc:
        raise enrollment_management_error(exc) from None


@router.post(
    "/{enrollment_id}/activate", summary="Activar una matrícula",
    response_model=EnrollmentRead,
    dependencies=[Depends(check_request_origin)],
)
def activate_enrollment(
    enrollment_id: int,
    data: EnrollmentStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Activar una matrícula.

    Entrada: enrollment_id, data."""
    try:
        return set_enrollment_active(
            enrollment_id=enrollment_id,
            active=True,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        EnrollmentNotFoundError,
        EnrollmentConflictError,
    ) as exc:
        raise enrollment_management_error(exc) from None


@router.post(
    "/{enrollment_id}/deactivate", summary="Desactivar una matrícula",
    response_model=EnrollmentRead,
    dependencies=[Depends(check_request_origin)],
)
def deactivate_enrollment(
    enrollment_id: int,
    data: EnrollmentStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Desactivar una matrícula.

    Entrada: enrollment_id, data."""
    try:
        return set_enrollment_active(
            enrollment_id=enrollment_id,
            active=False,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        EnrollmentNotFoundError,
        EnrollmentConflictError,
    ) as exc:
        raise enrollment_management_error(exc) from None
