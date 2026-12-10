"""Interfaz HTTP. Registro y anulación de movimientos con autoría, fechas y puntuación histórica.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from app.api.auth import check_request_origin
from app.api.dependencies import require_roles

from app.models import User

from app.schemas.karma_transaction import (
    KarmaTransactionCreate,
    KarmaTransactionRead,
)

from app.services.karma_transaction_service import (
    register_karma_transaction,
    TransactionAccessError,
    TransactionConflictError,
    TransactionValidationError,
)


from fastapi import Path

from app.schemas.karma_query import KarmaMovementRead

from app.schemas.karma_transaction import (
    KarmaTransactionCancelRequest,
)

from app.services.karma_cancellation_service import (
    cancel_karma_transaction,
    CancellationNotFoundError,
    CancellationConflictError,
)



router = APIRouter(
    prefix="/api/teacher/karma-transactions",
    tags=["Profesorado - Movimientos de Karma"],
)


@router.post(
    "", summary="Registrar un movimiento de karma",
    response_model=KarmaTransactionRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(check_request_origin)],
)
def register_transaction_endpoint(
    data: KarmaTransactionCreate,
    response: Response,
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Registra un movimiento o recupera un reintento.

    PEC2: CU05, RF07, RF08, BR09, BR10.
    Entrada: data."""

    try:
        transaction, created = register_karma_transaction(
            data=data,
            teacher_user_id=teacher.id,
        )

    except TransactionAccessError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc),
        ) from None

    except TransactionConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None

    except TransactionValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None

    # Primera creación: 201.
    # Reintento idéntico: 200.
    response.status_code = (
        status.HTTP_201_CREATED
        if created
        else status.HTTP_200_OK
    )

    return transaction



@router.post(
    "/{transaction_id}/cancel", summary="Anular un movimiento de karma",
    response_model=KarmaMovementRead,
    dependencies=[Depends(check_request_origin)],
)
def cancel_transaction_endpoint(
    data: KarmaTransactionCancelRequest,
    transaction_id: int = Path(gt=0),
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Anula un movimiento de Karma autorizado.

    PEC2: CU06, RF18, RF19, RF20, BR11.
    Entrada: data, transaction_id."""

    try:
        return cancel_karma_transaction(
            transaction_id=transaction_id,
            data=data,
            teacher_user_id=teacher.id,
        )

    except CancellationNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from None

    except CancellationConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from None
