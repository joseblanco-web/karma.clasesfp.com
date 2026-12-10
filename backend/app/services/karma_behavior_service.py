"""Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU18, RF05, RF06, RF22, BR09"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal

from app.models import (
    AuditLog,
    KarmaBehavior,
)

from app.schemas.karma_behavior import (
    KarmaBehaviorCreate,
    KarmaBehaviorRead,
)


class BehaviorConflictError(Exception):
    """Ya existe una conducta o se incumple una restricción."""


def create_behavior(
    data: KarmaBehaviorCreate,
    administrator_id: int,
) -> KarmaBehaviorRead:
    """Crea una conducta y registra su auditoría.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:

            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            # Comprobar que el nombre no existe.
            # SQLite utiliza COLLATE NOCASE.
            existing = db.scalar(
                select(KarmaBehavior.id).where(
                    KarmaBehavior.name == data.name
                )
            )

            if existing is not None:
                raise BehaviorConflictError(
                    "Ya existe una conducta con ese nombre"
                )

            # Crear la conducta.
            behavior = KarmaBehavior(
                name=data.name,
                type=data.type,
                points=data.points,
                is_active=True,
            )

            db.add(behavior)
            db.flush()

            # Registrar la creación en AuditLog.
            audit = AuditLog(
                user_id=administrator_id,
                action="CREATE",
                entity_type="KarmaBehavior",
                entity_id=behavior.id,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "name": behavior.name,
                    "type": behavior.type,
                    "points": behavior.points,
                    "is_active": True,
                },
            )

            db.add(audit)

            result = KarmaBehaviorRead.model_validate(
                behavior
            )

            db.commit()

            return result

    except IntegrityError as exc:
        raise BehaviorConflictError(
            "La base de datos ha rechazado "
            "la creación de la conducta"
        ) from exc
