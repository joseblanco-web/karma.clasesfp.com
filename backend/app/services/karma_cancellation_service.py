"""Anulación irreversible del movimiento y escritura del evento de auditoría en la misma transacción.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU06, RF18, RF19, RF20, BR06, BR08, BR11, RNF06"""


from sqlalchemy import and_, select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal

from app.models import (
    AuditLog,
    Enrollment,
    Group,
    KarmaTransaction,
    SystemSettings,
    TeachingAssignment,
    User,
)

from app.schemas.karma_query import KarmaMovementRead

from app.schemas.karma_transaction import (
    KarmaTransactionCancelRequest,
)

from app.services.karma_transaction_service import (
    utc_timestamp,
)


class CancellationNotFoundError(Exception):
    """Movimiento inexistente o no autorizado."""


class CancellationConflictError(Exception):
    """El movimiento ya está anulado o no puede anularse."""


def cancel_karma_transaction(
    transaction_id: int,
    data: KarmaTransactionCancelRequest,
    teacher_user_id: int,
) -> KarmaMovementRead:
    """
    Anula un movimiento autorizado sin eliminarlo.

    El movimiento y su auditoría se actualizan
    dentro de una única transacción SQLite.
    """

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # 1. Buscar el movimiento comprobando
            #    simultáneamente los permisos docentes.
            statement = (
                select(KarmaTransaction)
                .join(
                    Enrollment,
                    Enrollment.id
                    == KarmaTransaction.enrollment_id,
                )
                .join(
                    Group,
                    Group.id == Enrollment.group_id,
                )
                .join(
                    SystemSettings,
                    and_(
                        SystemSettings.id == 1,
                        Group.academic_year
                        == SystemSettings.current_academic_year,
                    ),
                )
                .join(
                    TeachingAssignment,
                    and_(
                        TeachingAssignment.group_id == Group.id,
                        TeachingAssignment.teacher_user_id
                        == teacher_user_id,
                        TeachingAssignment.is_active.is_(True),
                    ),
                )
                .join(
                    User,
                    and_(
                        User.id
                        == TeachingAssignment.teacher_user_id,
                        User.role == "TEACHER",
                        User.is_active.is_(True),
                        User.must_change_password.is_(False),
                    ),
                )
                .where(
                    KarmaTransaction.id == transaction_id
                )
            )

            transaction = db.scalar(statement)

            if transaction is None:
                raise CancellationNotFoundError(
                    "El movimiento no existe o no "
                    "tienes permiso para anularlo"
                )

            # 2. Solo puede anularse una vez.
            if transaction.is_cancelled:
                raise CancellationConflictError(
                    "El movimiento ya está anulado"
                )

            # 3. Registrar los datos de cancelación.
            now = utc_timestamp()

            if now < transaction.created_at:
                raise CancellationConflictError(
                    "La fecha de anulación no puede "
                    "ser anterior a la creación"
                )

            # BR11. El movimiento se conserva; la marca, el motivo y el evento de auditoría se confirman juntos.
            transaction.is_cancelled = True
            transaction.cancelled_by_user_id = teacher_user_id
            transaction.cancelled_at = now
            transaction.cancellation_reason = data.reason

            # Ejecutar el UPDATE. Aquí SQLite
            # comprueba sus restricciones y triggers.
            db.flush()

            # 4. Registrar auditoría.
            # El motivo permanece en KarmaTransaction;
            # no lo duplicamos en AuditLog.
            audit = AuditLog(
                user_id=teacher_user_id,
                action="CANCEL",
                entity_type="KarmaTransaction",
                entity_id=transaction.id,
                created_at=now,
                old_values={
                    "is_cancelled": False,
                },
                new_values={
                    "is_cancelled": True,
                    "cancelled_by_user_id": teacher_user_id,
                    "cancelled_at": now,
                },
            )

            db.add(audit)

            result = KarmaMovementRead.model_validate(
                transaction
            )

            # 5. Confirmar anulación y auditoría.
            db.commit()

            return result

    except IntegrityError as exc:
        raise CancellationConflictError(
            "La base de datos ha rechazado "
            "la anulación del movimiento"
        ) from exc
