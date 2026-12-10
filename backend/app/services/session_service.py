"""Sesiones independientes por dispositivo, caducidad y revocación.

Servicio de sesiones individuales revocables de Karma FPGB.

El identificador aleatorio se entrega al cliente dentro de una cookie firmada.
En SQLite solo se almacena su resumen SHA-256.

Las funciones NO hacen commit: el llamador gestiona la transacción SQLAlchemy.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU01, CU02, RF01, RF35, RNF04"""

from dataclasses import dataclass
from hashlib import sha256
from secrets import token_urlsafe
from time import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserSession
from app.security.session_cookie import SESSION_ABSOLUTE_SECONDS


@dataclass(frozen=True)
class IssuedSession:
    """Secreto e instante de emisión necesarios para firmar la cookie de una sesión recién creada.

    Campos: secret, issued_at."""
    secret: str
    issued_at: int


def _token_hash(secret: str) -> str:
    """Deriva el hash SHA-256 del secreto individual que permite localizar la sesión persistida.

    Devuelve str."""
    return sha256(secret.encode("ascii")).hexdigest()


def create_user_session(
    db: Session,
    *,
    user_id: int,
    now: int | None = None,
) -> IssuedSession:
    """Crea una sesión sin confirmarla; devuelve el secreto y el instante inicial."""
    issued_at = int(time()) if now is None else now
    if type(issued_at) is not int or issued_at < 0:
        raise ValueError("Fecha de emisión no válida")
    if type(user_id) is not int or user_id < 1:
        raise ValueError("Usuario no válido")

    # 32 bytes aleatorios: 256 bits de entropía, formato URL-safe.
    secret = token_urlsafe(32)
    db.add(
        UserSession(
            user_id=user_id,
            token_hash=_token_hash(secret),
            created_at=issued_at,
            expires_at=issued_at + SESSION_ABSOLUTE_SECONDS,
            revoked_at=None,
        )
    )
    db.flush()
    return IssuedSession(secret=secret, issued_at=issued_at)


def get_valid_user_session(
    db: Session,
    *,
    user_id: int,
    secret: str,
    issued_at: int,
    now: int | None = None,
) -> UserSession | None:
    """Verifica que el identificador sigue activo, pertenece al usuario y no expiró."""
    current = int(time()) if now is None else now
    if (
        type(user_id) is not int or user_id < 1
        or type(issued_at) is not int or issued_at < 0
        or type(current) is not int or current < 0
        or not isinstance(secret, str)
        or len(secret) != 43
        or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-" for c in secret)
    ):
        return None

    row = db.scalar(
        select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.token_hash == _token_hash(secret),
            UserSession.created_at == issued_at,
            UserSession.expires_at > current,
            UserSession.revoked_at.is_(None),
        )
    )
    return row


def revoke_user_session(
    db: Session,
    *,
    user_id: int,
    secret: str,
    now: int | None = None,
) -> bool:
    """Revoca solo la sesión indicada. La revocación se confirma con el commit externo."""
    current = int(time()) if now is None else now
    if (
        type(current) is not int or current < 0
        or type(user_id) is not int or user_id < 1
        or not isinstance(secret, str)
        or len(secret) != 43
        or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-" for c in secret)
    ):
        return False

    row = db.scalar(
        select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.token_hash == _token_hash(secret),
            UserSession.revoked_at.is_(None),
        )
    )
    if row is None:
        return False

    row.revoked_at = max(current, row.created_at)
    db.flush()
    return True
