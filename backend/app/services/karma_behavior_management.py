"""Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU18, RF05, RF06, RF22, BR09"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import (
    AuditLog,
    KarmaBehavior,
    KarmaTransaction,
)
from app.schemas.karma_behavior import (
    KarmaBehaviorRead,
    KarmaBehaviorUpdateRequest,
)
from app.services.karma_behavior_service import (
    BehaviorConflictError,
)


class BehaviorNotFoundError(Exception):
    """La conducta no existe."""


class BehaviorValidationError(Exception):
    """El tipo y los puntos no son compatibles."""


def get_checked_behavior(
    db: Session,
    behavior_id: int,
    expected: KarmaBehaviorRead,
) -> KarmaBehavior:
    """Comprueba existencia y concurrencia."""

    behavior = db.get(KarmaBehavior, behavior_id)

    if behavior is None:
        raise BehaviorNotFoundError(
            "La conducta no existe"
        )

    current = KarmaBehaviorRead.model_validate(behavior)

    if current.model_dump() != expected.model_dump():
        raise BehaviorConflictError(
            "La conducta ha cambiado desde que se consultó. "
            "Actualiza su ficha antes de guardar."
        )

    return behavior


def audit_behavior_change(
    db: Session,
    administrator_id: int,
    behavior_id: int,
    action: str,
    old_values: dict,
    new_values: dict,
) -> None:
    """Registra la operación en AuditLog.

    Añade el registro a la sesión recibida; la confirmación corresponde al llamador."""

    db.add(
        AuditLog(
            user_id=administrator_id,
            action=action,
            entity_type="KarmaBehavior",
            entity_id=behavior_id,
            created_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=old_values,
            new_values=new_values,
        )
    )


def update_behavior(
    behavior_id: int,
    data: KarmaBehaviorUpdateRequest,
    administrator_id: int,
) -> KarmaBehaviorRead:
    """Modifica una conducta sin alterar movimientos históricos.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            behavior = get_checked_behavior(
                db, behavior_id, data.expected
            )

            # Combinar los valores actuales con
            # los campos enviados en la petición.
            fields = ("name", "type", "points")

            proposed = {
                field: (
                    getattr(data.changes, field)
                    if field in data.changes.model_fields_set
                    else getattr(behavior, field)
                )
                for field in fields
            }

            # Validar la puntuación resultante.
            if (
                proposed["type"] == "POSITIVE"
                and proposed["points"] <= 0
            ):
                raise BehaviorValidationError(
                    "Una conducta positiva debe sumar puntos"
                )

            if (
                proposed["type"] == "NEGATIVE"
                and proposed["points"] >= 0
            ):
                raise BehaviorValidationError(
                    "Una conducta negativa debe restar puntos"
                )

            # Detectar los campos modificados.
            changes = {
                field: (
                    getattr(behavior, field),
                    proposed[field],
                )
                for field in fields
                if getattr(behavior, field) != proposed[field]
            }

            # No registrar operaciones sin cambios.
            if not changes:
                return KarmaBehaviorRead.model_validate(
                    behavior
                )

            # Si existen movimientos históricos,
            # el tipo de conducta es inmutable.
            if "type" in changes:
                used = db.scalar(
                    select(KarmaTransaction.id)
                    .where(
                        KarmaTransaction.behavior_id
                        == behavior.id
                    )
                    .limit(1)
                )

                if used is not None:
                    raise BehaviorConflictError(
                        "No puede cambiarse el tipo "
                        "de una conducta que ya se ha utilizado"
                    )

            # Verificar nombre único (COLLATE NOCASE).
            if "name" in changes:
                existing = db.scalar(
                    select(KarmaBehavior.id).where(
                        KarmaBehavior.name == proposed["name"],
                        KarmaBehavior.id != behavior.id,
                    )
                )

                if existing is not None:
                    raise BehaviorConflictError(
                        "Ya existe otra conducta con ese nombre"
                    )

            old_values = {
                field: old
                for field, (old, new) in changes.items()
            }

            new_values = {
                field: new
                for field, (old, new) in changes.items()
            }

            for field, (_, new) in changes.items():
                setattr(behavior, field, new)

            db.flush()

            audit_behavior_change(
                db,
                administrator_id,
                behavior.id,
                "UPDATE",
                old_values,
                new_values,
            )

            result = KarmaBehaviorRead.model_validate(
                behavior
            )

            db.commit()

            return result

    except IntegrityError as exc:
        raise BehaviorConflictError(
            "La modificación incumple una restricción "
            "de integridad de la conducta"
        ) from exc


def set_behavior_active(
    behavior_id: int,
    active: bool,
    expected: KarmaBehaviorRead,
    administrator_id: int,
) -> KarmaBehaviorRead:
    """Activa o desactiva una conducta.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            behavior = get_checked_behavior(
                db, behavior_id, expected
            )

            # Si el estado ya es el solicitado,
            # no hay cambios ni nueva auditoría.
            if behavior.is_active == active:
                return KarmaBehaviorRead.model_validate(
                    behavior
                )

            previous_state = behavior.is_active
            behavior.is_active = active

            db.flush()

            audit_behavior_change(
                db,
                administrator_id,
                behavior.id,
                "ACTIVATE" if active else "DEACTIVATE",
                {"is_active": previous_state},
                {"is_active": active},
            )

            result = KarmaBehaviorRead.model_validate(
                behavior
            )

            db.commit()

            return result

    except IntegrityError as exc:
        raise BehaviorConflictError(
            "No se ha podido modificar "
            "el estado de la conducta"
        ) from exc
