"""Interfaz HTTP. Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU16, RF04, BR03"""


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

from app.models import Student, User
from app.schemas.student import StudentCreate, StudentRead

from app.services.student_service import (
    create_student,
    StudentConflictError,
    StudentValidationError,
)


from app.schemas.student import (
    StudentUpdateRequest,
    StudentLinkAccountRequest,
    StudentUnlinkAccountRequest,
)

from app.services.student_management import (
    update_student,
    link_student_account,
    unlink_student_account,
    StudentNotFoundError,
)


router = APIRouter(
    prefix="/api/admin/students",
    tags=["Gestión académica - Estudiantes"],
)


@router.get(
    "", summary="Listar estudiantes",
    response_model=list[StudentRead],
)
def list_students(
    nia: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta y filtra estudiantes.

    Entrada: nia, offset, limit."""

    statement = select(Student)

    if nia is not None:
        statement = statement.where(
            Student.nia == nia.strip()
        )

    statement = (
        statement
        .order_by(
            Student.last_name,
            Student.first_name,
            Student.id,
        )
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get(
    "/{student_id}", summary="Consultar un estudiante",
    response_model=StudentRead,
)
def get_student(
    student_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Obtiene un estudiante por su identificador.

    Entrada: student_id."""

    student = db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="El estudiante no existe",
        )

    return student


@router.post(
    "", summary="Crear un estudiante",
    response_model=StudentRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_student_endpoint(
    data: StudentCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Registra un estudiante.

    Entrada: data."""

    try:
        return create_student(
            data=data,
            administrator_id=admin.id,
        )

    except StudentConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None

    except StudentValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


def student_management_error(exc: Exception) -> HTTPException:
    """Traduce el error de dominio al estado HTTP que devuelve la ruta.

    Entrada: exc.
    Devuelve HTTPException."""
    if isinstance(exc, StudentNotFoundError):
        code = 404
    elif isinstance(exc, StudentConflictError):
        code = 409
    elif isinstance(exc, StudentValidationError):
        code = 422
    else:
        raise exc

    return HTTPException(
        status_code=code,
        detail=str(exc),
    )


@router.patch(
    "/{student_id}", summary="Modificar un estudiante",
    response_model=StudentRead,
    dependencies=[Depends(check_request_origin)],
)
def update_student_endpoint(
    student_id: int,
    data: StudentUpdateRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Modificar un estudiante.

    Entrada: student_id, data."""
    try:
        return update_student(
            student_id=student_id,
            data=data,
            administrator_id=admin.id,
        )
    except (
        StudentNotFoundError,
        StudentConflictError,
        StudentValidationError,
    ) as exc:
        raise student_management_error(exc) from None


@router.post(
    "/{student_id}/link-account", summary="Vincular una cuenta",
    response_model=StudentRead,
    dependencies=[Depends(check_request_origin)],
)
def link_account_endpoint(
    student_id: int,
    data: StudentLinkAccountRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Vincular una cuenta.

    Entrada: student_id, data."""
    try:
        return link_student_account(
            student_id=student_id,
            expected=data.expected,
            user_id=data.user_id,
            administrator_id=admin.id,
        )
    except (
        StudentNotFoundError,
        StudentConflictError,
        StudentValidationError,
    ) as exc:
        raise student_management_error(exc) from None


@router.post(
    "/{student_id}/unlink-account", summary="Desvincular una cuenta",
    response_model=StudentRead,
    dependencies=[Depends(check_request_origin)],
)
def unlink_account_endpoint(
    student_id: int,
    data: StudentUnlinkAccountRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Desvincular una cuenta.

    Entrada: student_id, data."""
    try:
        return unlink_student_account(
            student_id=student_id,
            expected=data.expected,
            administrator_id=admin.id,
        )
    except (
        StudentNotFoundError,
        StudentConflictError,
        StudentValidationError,
    ) as exc:
        raise student_management_error(exc) from None
