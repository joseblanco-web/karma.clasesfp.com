"""Interfaz HTTP. Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU18, RF05, RF06, RF22, BR09"""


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

from app.models import KarmaBehavior, User

from app.schemas.karma_behavior import (
    BehaviorType,
    KarmaBehaviorCreate,
    KarmaBehaviorRead,
)

from app.services.karma_behavior_service import (
    create_behavior,
    BehaviorConflictError,
)


from app.schemas.karma_behavior import (
    KarmaBehaviorUpdateRequest,
    KarmaBehaviorStatusRequest,
)

from app.services.karma_behavior_management import (
    update_behavior,
    set_behavior_active,
    BehaviorNotFoundError,
    BehaviorValidationError,
)


router = APIRouter(
    prefix="/api/admin/behaviors",
    tags=["Karma - Catálogo de conductas"],
)


@router.get(
    "", summary="Listar conductas",
    response_model=list[KarmaBehaviorRead],
)
def list_behaviors(
    behavior_type: BehaviorType | None = Query(
        default=None
    ),
    is_active: bool | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta el catálogo de conductas.

    Entrada: behavior_type, is_active, offset, limit."""

    statement = select(KarmaBehavior)

    if behavior_type is not None:
        statement = statement.where(
            KarmaBehavior.type == behavior_type
        )

    if is_active is not None:
        statement = statement.where(
            KarmaBehavior.is_active == is_active
        )

    statement = (
        statement
        .order_by(KarmaBehavior.name)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get(
    "/{behavior_id}", summary="Consultar una conducta",
    response_model=KarmaBehaviorRead,
)
def get_behavior(
    behavior_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta una conducta por su identificador.

    Entrada: behavior_id."""

    behavior = db.get(KarmaBehavior, behavior_id)

    if behavior is None:
        raise HTTPException(
            status_code=404,
            detail="La conducta no existe",
        )

    return behavior


@router.post(
    "", summary="Crear una conducta",
    response_model=KarmaBehaviorRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def create_behavior_endpoint(
    data: KarmaBehaviorCreate,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Crea una conducta positiva o negativa.

    Entrada: data."""

    try:
        return create_behavior(
            data=data,
            administrator_id=admin.id,
        )

    except BehaviorConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None



def behavior_management_error(
    exc: Exception,
) -> HTTPException:

    """Traduce el error de dominio al estado HTTP que devuelve la ruta.

    Entrada: exc.
    Devuelve HTTPException."""
    if isinstance(exc, BehaviorNotFoundError):
        code = 404
    elif isinstance(exc, BehaviorConflictError):
        code = 409
    elif isinstance(exc, BehaviorValidationError):
        code = 422
    else:
        raise exc

    return HTTPException(
        status_code=code,
        detail=str(exc),
    )


@router.patch(
    "/{behavior_id}", summary="Modificar una conducta",
    response_model=KarmaBehaviorRead,
    dependencies=[Depends(check_request_origin)],
)
def update_behavior_endpoint(
    behavior_id: int,
    data: KarmaBehaviorUpdateRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Modificar una conducta.

    Entrada: behavior_id, data."""
    try:
        return update_behavior(
            behavior_id=behavior_id,
            data=data,
            administrator_id=admin.id,
        )

    except (
        BehaviorNotFoundError,
        BehaviorConflictError,
        BehaviorValidationError,
    ) as exc:
        raise behavior_management_error(exc) from None


@router.post(
    "/{behavior_id}/activate", summary="Activar una conducta",
    response_model=KarmaBehaviorRead,
    dependencies=[Depends(check_request_origin)],
)
def activate_behavior(
    behavior_id: int,
    data: KarmaBehaviorStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Activar una conducta.

    Entrada: behavior_id, data."""
    try:
        return set_behavior_active(
            behavior_id=behavior_id,
            active=True,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        BehaviorNotFoundError,
        BehaviorConflictError,
        BehaviorValidationError,
    ) as exc:
        raise behavior_management_error(exc) from None


@router.post(
    "/{behavior_id}/deactivate", summary="Desactivar una conducta",
    response_model=KarmaBehaviorRead,
    dependencies=[Depends(check_request_origin)],
)
def deactivate_behavior(
    behavior_id: int,
    data: KarmaBehaviorStatusRequest,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
):
    """Desactivar una conducta.

    Entrada: behavior_id, data."""
    try:
        return set_behavior_active(
            behavior_id=behavior_id,
            active=False,
            expected=data.expected,
            administrator_id=admin.id,
        )

    except (
        BehaviorNotFoundError,
        BehaviorConflictError,
        BehaviorValidationError,
    ) as exc:
        raise behavior_management_error(exc) from None
