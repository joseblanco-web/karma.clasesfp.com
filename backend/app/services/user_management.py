"""Cuenta de acceso, rol, estado y operaciones de administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU14, RF03, BR01, RNF04"""


from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import AuditLog, User
from app.schemas.user import (
    UserRead,
    UserUpdateRequest,
)


class UserNotFoundError(Exception):
    """Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración."""
    pass


class UserConflictError(Exception):
    """Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración."""
    pass


class UserValidationError(Exception):
    """Error de dominio que interrumpe la operación de cuenta de acceso, rol, estado y operaciones de administración."""
    pass


def audit_change(
    db: Session,
    actor_id: int,
    target_id: int,
    action: str,
    old_values: dict,
    new_values: dict,
):
    """Añade a la sesión el evento de auditoría de la cuenta modificada.

    Entrada: actor_id, target_id, action, old_values, new_values."""
    db.add(
        AuditLog(
            user_id=actor_id,
            action=action,
            entity_type="User",
            entity_id=target_id,
            created_at=datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=old_values,
            new_values=new_values,
        )
    )


def update_user(
    user_id: int,
    data: UserUpdateRequest,
    administrator_id: int,
) -> UserRead:
    """Modifica una cuenta con control de concurrencia.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")

            user = db.get(User, user_id)

            if user is None:
                raise UserNotFoundError(
                    "El usuario no existe"
                )

            expected = data.expected

            current_state = {
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role,
                "is_active": user.is_active,
            }

            if current_state != expected.model_dump():
                raise UserConflictError(
                    "La cuenta ha cambiado desde que se consultó. "
                    "Actualiza la ficha antes de guardar."
                )

            old_values = {}
            new_values = {}

            for field in data.changes.model_fields_set:
                old = getattr(user, field)
                new = getattr(data.changes, field)

                if old != new:
                    old_values[field] = old
                    new_values[field] = new
                    setattr(user, field, new)

            # Nombre y apellidos obligatorios para
            # profesores y administradores.
            if user.role in ("ADMINISTRATOR", "TEACHER"):
                if not user.first_name or not user.last_name:
                    raise UserValidationError(
                        "El nombre y los apellidos son obligatorios"
                    )

            if old_values:
                audit_change(
                    db,
                    administrator_id,
                    user.id,
                    "UPDATE",
                    old_values,
                    new_values,
                )

                db.commit()

            # Si no hay cambios, no creamos auditoría.
            return UserRead.model_validate(user)

    except IntegrityError as exc:
        raise UserConflictError(
            "El correo ya existe o se ha incumplido "
            "una restricción de la base de datos"
        ) from exc


def set_user_active(
    user_id: int,
    active: bool,
    expected_is_active: bool,
    administrator_id: int,
) -> UserRead:
    """Activa o desactiva una cuenta sin eliminarla.

    Confirma la transacción en esta operación."""

    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")

        user = db.get(User, user_id)

        if user is None:
            raise UserNotFoundError("El usuario no existe")

        if user.is_active != expected_is_active:
            raise UserConflictError(
                "El estado del usuario ha cambiado. "
                "Actualiza la ficha."
            )

        if not active and user.id == administrator_id:
            raise UserConflictError(
                "No puedes desactivar tu propia cuenta"
            )

        if user.is_active == active:
            return UserRead.model_validate(user)

        if user.role == "ADMINISTRATOR" and not active:
            active_admins = db.scalar(
                select(func.count())
                .select_from(User)
                .where(
                    User.role == "ADMINISTRATOR",
                    User.is_active.is_(True),
                )
            )

            if active_admins <= 1:
                raise UserConflictError(
                    "Debe permanecer al menos "
                    "un administrador activo"
                )

        old_values = {
            "is_active": user.is_active,
            "session_version": user.session_version,
        }

        user.is_active = active
        user.session_version += 1

        new_values = {
            "is_active": user.is_active,
            "session_version": user.session_version,
        }

        audit_change(
            db,
            administrator_id,
            user.id,
            "ACTIVATE" if active else "DEACTIVATE",
            old_values,
            new_values,
        )

        db.commit()

        return UserRead.model_validate(user)
