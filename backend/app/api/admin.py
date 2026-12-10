"""Interfaz HTTP. Administración de cuentas, estados, permisos y restablecimiento de contraseñas.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU14, RF03, RF37, RF38, BR01, BR21, RNF04"""


from fastapi import APIRouter, Depends

from app.api.dependencies import require_roles
from app.models import User


from fastapi import HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db

from app.schemas.user import (
    UserCreate,
    UserRead,
    UserRole,
)

from app.services.user_service import (
    create_user,
    DuplicateEmailError,
    UserCreationError,
)


from app.schemas.user import (
    UserUpdateRequest,
    UserStatusRequest,
)

from app.services.user_management import (
    update_user,
    set_user_active,
    UserNotFoundError,
    UserConflictError,
    UserValidationError,
)



router = APIRouter(
    prefix="/api/admin",
    tags=["Administración"],
)


@router.get("/access-check", summary="Comprobar el acceso administrativo")
def check_admin_access(
    user: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Comprueba que el usuario tiene permisos de administración."""

    return {
        "status": "ok",
        "role": user.role,
    }


@router.post(
    "/users", summary="Crear un usuario",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_user_endpoint(
    data: UserCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Crea una cuenta de profesor o estudiante.

    Entrada: data."""

    try:
        return create_user(
            data=data,
            administrator_id=admin.id,
        )

    except DuplicateEmailError:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una cuenta con ese correo",
        ) from None

    except UserCreationError:
        raise HTTPException(
            status_code=409,
            detail=(
                "No se pudo crear la cuenta: "
                "se ha incumplido una restricción de datos"
            ),
        ) from None


@router.get(
    "/users", summary="Listar usuarios",
    response_model=list[UserRead],
)
def list_users(
    role: UserRole | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta las cuentas de usuario.

    Entrada: role, offset, limit."""

    statement = select(User)

    if role is not None:
        statement = statement.where(
            User.role == role
        )

    statement = (
        statement
        .order_by(User.id)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()



def user_management_http_error(exc: Exception) -> HTTPException:
    """Convierte errores del dominio en respuestas HTTP.

    Entrada: exc.
    Devuelve HTTPException."""

    if isinstance(exc, UserNotFoundError):
        code = 404
    elif isinstance(exc, UserConflictError):
        code = 409
    elif isinstance(exc, UserValidationError):
        code = 422
    else:
        raise exc

    return HTTPException(
        status_code=code,
        detail=str(exc),
    )


@router.get(
    "/users/{user_id}", summary="Consultar un usuario",
    response_model=UserRead,
)
def get_user_endpoint(
    user_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consultar un usuario.

    Entrada: user_id."""
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="El usuario no existe",
        )

    return user


@router.patch(
    "/users/{user_id}", summary="Modificar un usuario",
    response_model=UserRead,
    dependencies=[Depends(check_request_origin)],
)
def update_user_endpoint(
    user_id: int,
    data: UserUpdateRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Modificar un usuario.

    Entrada: user_id, data."""
    try:
        return update_user(
            user_id=user_id,
            data=data,
            administrator_id=admin.id,
        )
    except (
        UserNotFoundError,
        UserConflictError,
        UserValidationError,
    ) as exc:
        raise user_management_http_error(exc) from None


@router.post(
    "/users/{user_id}/activate", summary="Activar un usuario",
    response_model=UserRead,
    dependencies=[Depends(check_request_origin)],
)
def activate_user(
    user_id: int,
    data: UserStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Activar un usuario.

    Entrada: user_id, data."""
    try:
        return set_user_active(
            user_id=user_id,
            active=True,
            expected_is_active=data.expected_is_active,
            administrator_id=admin.id,
        )
    except (
        UserNotFoundError,
        UserConflictError,
    ) as exc:
        raise user_management_http_error(exc) from None


@router.post(
    "/users/{user_id}/deactivate", summary="Desactivar un usuario",
    response_model=UserRead,
    dependencies=[Depends(check_request_origin)],
)
def deactivate_user(
    user_id: int,
    data: UserStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Desactivar un usuario.

    Entrada: user_id, data."""
    try:
        return set_user_active(
            user_id=user_id,
            active=False,
            expected_is_active=data.expected_is_active,
            administrator_id=admin.id,
        )
    except (
        UserNotFoundError,
        UserConflictError,
    ) as exc:
        raise user_management_http_error(exc) from None


from pydantic import BaseModel, ConfigDict
from app.services.password_reset_service import PasswordResetResult, reset_user_password


class AdminPasswordResetRequest(BaseModel):
    """Datos que la ruta administrativa exige antes de restablecer la contraseña.

    Campos: expected_is_active."""
    model_config = ConfigDict(extra="forbid")
    expected_is_active: bool


@router.post(
    "/users/{user_id}/reset-password", summary="Restablecer la contraseña de un usuario",
    response_model=PasswordResetResult,
    dependencies=[Depends(check_request_origin)],
)
def reset_password_endpoint(
    user_id: int,
    data: AdminPasswordResetRequest,
    admin: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Restablecer la contraseña de un usuario.

    Entrada: user_id, data."""
    try:
        return reset_user_password(
            user_id=user_id,
            administrator_id=admin.id,
            expected_is_active=data.expected_is_active,
        )
    except (UserNotFoundError, UserConflictError) as exc:
        raise user_management_http_error(exc) from None
