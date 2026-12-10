"""Cuenta de acceso, rol, estado y operaciones de administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU14, RF03, BR01, RNF04"""


from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.models import User, AuditLog
from app.schemas.user import UserCreate
from app.security.passwords import hash_password


class DuplicateEmailError(Exception):
    """El correo ya pertenece a otra cuenta."""


class UserCreationError(Exception):
    """La base de datos ha rechazado la creación."""


def create_user(
    data: UserCreate,
    administrator_id: int,
) -> User:
    """Crea una cuenta y registra su auditoría.

    Confirma la transacción en esta operación."""

    try:
        with SessionLocal() as db:
            # Adquirimos el bloqueo de escritura antes
            # de comprobar la unicidad del correo.
            db.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            existing = db.scalar(
                select(User.id).where(
                    User.email == str(data.email)
                )
            )

            if existing is not None:
                raise DuplicateEmailError()

            user = User(
                email=str(data.email),
                role=data.role,
                first_name=data.first_name,
                last_name=data.last_name,
                password_hash=hash_password(
                    data.password.get_secret_value()
                ),
                is_active=True,
                must_change_password=True,
                session_version=1,
            )

            db.add(user)
            db.flush()

            audit = AuditLog(
                user_id=administrator_id,
                action="CREATE",
                entity_type="User",
                entity_id=user.id,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "role": user.role,
                    "is_active": True,
                    "must_change_password": True,
                    "session_version": 1,
                },
            )

            db.add(audit)
            db.commit()

            return user

    except IntegrityError as exc:
        raise UserCreationError() from exc
