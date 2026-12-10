"""Restablecimiento administrativo de la contraseña y revocación de sesiones anteriores.

CU14: restablecimiento administrativo de contraseñas temporales.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU14, RF37, RF38, BR21"""
from datetime import datetime, timezone
from secrets import choice
from string import ascii_letters, digits

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import AuditLog, User
from app.security.passwords import hash_password
from app.services.user_management import UserNotFoundError, UserConflictError

_ALPHABET = ascii_letters + digits + "-_"


class PasswordResetResult(BaseModel):
    """Respuesta del restablecimiento con el identificador de cuenta y la contraseña temporal de entrega.

    Campos: user_id, temporary_password."""
    user_id: int
    temporary_password: str


def reset_user_password(*, user_id: int, administrator_id: int,
                        expected_is_active: bool) -> PasswordResetResult:
    """Devuelve el secreto únicamente en esta respuesta, sin guardarlo ni auditarlo.

    Confirma la transacción en esta operación."""
    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        target = db.get(User, user_id)
        if target is None:
            raise UserNotFoundError("La cuenta no existe.")
        if target.id == administrator_id:
            raise UserConflictError("No puedes restablecer tu propia contraseña.")
        if target.is_active != expected_is_active:
            raise UserConflictError("El estado de la cuenta ha cambiado. Actualiza la ficha.")
        if not target.is_active:
            raise UserConflictError("No se puede restablecer una cuenta inactiva.")

        temporary = "".join(choice(_ALPHABET) for _ in range(24))
        previous = {
            "must_change_password": target.must_change_password,
            "session_version": target.session_version,
        }
        target.password_hash = hash_password(temporary)
        target.must_change_password = True
        target.session_version += 1
        db.add(AuditLog(
            user_id=administrator_id,
            action="UPDATE",
            entity_type="User",
            entity_id=target.id,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            old_values=previous,
            new_values={
                "must_change_password": True,
                "session_version": target.session_version,
            },
        ))
        db.commit()
        return PasswordResetResult(user_id=target.id, temporary_password=temporary)
