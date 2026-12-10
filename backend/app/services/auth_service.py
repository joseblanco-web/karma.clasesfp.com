"""Verificación de las credenciales de una cuenta activa.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU01, RF01, RNF03"""


from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security.passwords import (
    hash_password,
    verify_password,
)


# Hash ficticio para realizar una verificación
# incluso cuando el usuario no existe.
DUMMY_PASSWORD_HASH = hash_password(
    "karma-fpgb-dummy-password"
)


def authenticate_user(
    session: Session,
    email: str,
    password: str,
) -> User | None:
    """
    Valida las credenciales de un usuario.

    Devuelve el usuario si son correctas
    y la cuenta está activa.

    En caso contrario, devuelve None.
    """

    normalized_email = email.strip().lower()

    user = session.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    # No revelamos si el correo existe.
    stored_hash = (
        user.password_hash
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    valid_password = verify_password(
        password,
        stored_hash,
    )

    if not valid_password:
        return None

    if user is None or not user.is_active:
        return None

    return user
