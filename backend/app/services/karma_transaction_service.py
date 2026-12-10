"""Registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal

from app.models import (
    AuditLog,
    Enrollment,
    Group,
    KarmaBehavior,
    KarmaTransaction,
    SystemSettings,
    TeachingAssignment,
    User,
)

from app.schemas.karma_transaction import (
    KarmaTransactionCreate,
    KarmaTransactionRead,
)


class TransactionAccessError(Exception):
    """El profesor no está autorizado."""


class TransactionConflictError(Exception):
    """Existe un conflicto con los datos."""


class TransactionValidationError(Exception):
    """La conducta no es válida."""


def utc_timestamp() -> str:
    """Fecha UTC con precisión de microsegundos."""

    return datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ"
    )


def register_karma_transaction(
    data: KarmaTransactionCreate,
    teacher_user_id: int,
) -> tuple[KarmaTransactionRead, bool]:
    """Registra Karma con autorización e idempotencia.

    Devuelve:
      (movimiento, True)  si se acaba de crear.
      (movimiento, False) si es un reintento idéntico.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # 1. Comprobar la cuenta docente.
            teacher = db.get(User, teacher_user_id)

            if (
                teacher is None
                or teacher.role != "TEACHER"
                or not teacher.is_active
                or teacher.must_change_password
            ):
                raise TransactionAccessError(
                    "La cuenta docente no está autorizada"
                )

            # 2. Comprobar autorización sobre
            #    la matrícula y el curso vigente.
            authorized_enrollment = db.scalar(
                select(Enrollment)
                .join(
                    Group,
                    Enrollment.group_id == Group.id,
                )
                .join(
                    SystemSettings,
                    Group.academic_year
                    == SystemSettings.current_academic_year,
                )
                .join(
                    TeachingAssignment,
                    TeachingAssignment.group_id == Group.id,
                )
                .where(
                    Enrollment.id == data.enrollment_id,
                    Enrollment.is_active.is_(True),
                    Group.is_active.is_(True),
                    TeachingAssignment.teacher_user_id
                    == teacher_user_id,
                    TeachingAssignment.is_active.is_(True),
                )
            )

            if authorized_enrollment is None:
                raise TransactionAccessError(
                    "No tienes una asignación activa "
                    "sobre esta matrícula en el curso vigente"
                )

            # 3. Comprobar si es un reintento.
            # Una clave identifica un intento lógico: antes de insertar se compara su contenido con el movimiento previo.
            key = str(data.idempotency_key)

            existing = db.scalar(
                select(KarmaTransaction).where(
                    KarmaTransaction.idempotency_key == key
                )
            )

            if existing is not None:
                # La misma clave nunca puede reutilizarse
                # para otra operación.
                same_request = (
                    existing.enrollment_id
                    == data.enrollment_id
                    and existing.behavior_id
                    == data.behavior_id
                    and existing.registered_by_user_id
                    == teacher_user_id
                    and existing.observation
                    == data.observation
                    and (data.occurred_at is None or existing.occurred_at ==
                         data.occurred_at.strftime('%Y-%m-%dT%H:%M:%S.%fZ'))
                )

                if not same_request:
                    raise TransactionConflictError(
                        "La clave de idempotencia ya pertenece "
                        "a una operación diferente"
                    )

                return (
                    KarmaTransactionRead.model_validate(
                        existing
                    ),
                    False,
                )

            # 4. Comprobar la conducta.
            behavior = db.get(
                KarmaBehavior,
                data.behavior_id,
            )

            if behavior is None:
                raise TransactionValidationError(
                    "La conducta no existe"
                )

            if not behavior.is_active:
                raise TransactionConflictError(
                    "La conducta está desactivada"
                )

            # 5. Registrar los valores actuales
            #    de la conducta como datos históricos.
            now = utc_timestamp()
            occurred_at = (
                data.occurred_at.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                if data.occurred_at is not None else now
            )
            # BR10. Se compara el instante de la conducta en UTC con el del alta para admitir registros retroactivos.
            if occurred_at > now:
                raise TransactionValidationError(
                    "La fecha de la conducta no puede ser futura."
                )

            # BR09 y RF22. El historial conserva el nombre y los puntos aplicados aunque cambie el catálogo.
            transaction = KarmaTransaction(
                enrollment_id=data.enrollment_id,
                behavior_id=behavior.id,
                registered_by_user_id=teacher_user_id,
                behavior_name_applied=behavior.name,
                points_applied=behavior.points,
                occurred_at=occurred_at,
                created_at=now,
                observation=data.observation,
                is_cancelled=False,
                cancelled_by_user_id=None,
                cancelled_at=None,
                cancellation_reason=None,
                idempotency_key=key,
            )

            db.add(transaction)
            db.flush()

            # RNF21. El alta del movimiento y la de su auditoría comparten el mismo commit.
            audit = AuditLog(
                user_id=teacher_user_id,
                action="CREATE",
                entity_type="KarmaTransaction",
                entity_id=transaction.id,
                created_at=now,
                old_values=None,
                new_values={
                    "enrollment_id": transaction.enrollment_id,
                    "behavior_id": transaction.behavior_id,
                    "registered_by_user_id": teacher_user_id,
                    "points_applied": transaction.points_applied,
                    "occurred_at": transaction.occurred_at,
                    "created_at": transaction.created_at,
                },
            )

            db.add(audit)

            result = KarmaTransactionRead.model_validate(
                transaction
            )

            db.commit()

            return result, True

    except IntegrityError as exc:
        raise TransactionConflictError(
            "La base de datos ha rechazado el movimiento "
            "por una restricción de integridad"
        ) from exc
