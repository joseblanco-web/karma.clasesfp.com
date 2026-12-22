"""Firma de la cookie y validación de su estructura, antigüedad e inactividad.

Cookie firmada para sesiones individuales revocables.

Versión v2: las cookies anteriores (sin secreto de sesión) no son aceptadas.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU02, RF01, RF35, RNF04"""

from dataclasses import dataclass
from time import time

from itsdangerous import BadSignature, URLSafeTimedSerializer

from app.core.config import settings


# Los navegadores comparten las cookies de un host entre sus puertos.
# Cada lanzador local selecciona el nombre mediante el puerto visible en el navegador.
SESSION_COOKIE_NAME = (
    "karma_session"
    if settings.session_cookie_port is None
    else f"karma_session_{settings.session_cookie_port}"
)
SESSION_IDLE_SECONDS = 30 * 60
SESSION_ABSOLUTE_SECONDS = 8 * 60 * 60

_ALLOWED_SECRET_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
)

signer = URLSafeTimedSerializer(
    secret_key=settings.session_secret.get_secret_value(),
    salt="karma-fpgb-session-v2",
)


def valid_session_secret(value: object) -> bool:
    """El secreto de token_urlsafe(32) tiene 43 caracteres URL-safe."""
    return (
        isinstance(value, str)
        and len(value) == 43
        and all(char in _ALLOWED_SECRET_CHARS for char in value)
    )


@dataclass(frozen=True)
class SessionData:
    """Datos verificados de la cookie: cuenta, versión, secreto de sesión e instantes de emisión y actividad.

    Campos: user_id, session_version, secret, issued_at, last_seen_at."""
    user_id: int
    session_version: int
    secret: str
    issued_at: int
    last_seen_at: int


def create_session(
    user_id: int,
    session_version: int,
    *,
    secret: str,
    issued_at: int | None = None,
) -> str:
    """Firma la sesión persistida sin alterar su identidad original."""
    now = int(time())
    start = now if issued_at is None else issued_at

    if (
        type(user_id) is not int or user_id < 1
        or type(session_version) is not int or session_version < 1
        or type(start) is not int or start < 0 or start > now
        or not valid_session_secret(secret)
    ):
        raise ValueError("Datos de sesión no válidos")

    return signer.dumps({
        "uid": user_id,
        "sv": session_version,
        "sid": secret,
        "iat": start,
        "seen": now,
    })


def read_session(
    token: str,
    *,
    now: int | None = None,
) -> SessionData | None:
    """Valida firma, formato, inactividad y duración absoluta."""
    try:
        payload = signer.loads(token, max_age=SESSION_ABSOLUTE_SECONDS)
    except (BadSignature, TypeError, ValueError):
        return None

    if not isinstance(payload, dict):
        return None

    uid = payload.get("uid")
    sv = payload.get("sv")
    sid = payload.get("sid")
    iat = payload.get("iat")
    seen = payload.get("seen")

    if any(type(value) is not int for value in (uid, sv, iat, seen)):
        return None
    if not valid_session_secret(sid):
        return None

    current = int(time()) if now is None else now
    if type(current) is not int or current < 0:
        return None
    if uid < 1 or sv < 1 or iat < 0:
        return None
    if iat > seen or seen > current:
        return None
    if current - iat >= SESSION_ABSOLUTE_SECONDS:
        return None
    if current - seen >= SESSION_IDLE_SECONDS:
        return None

    return SessionData(
        user_id=uid,
        session_version=sv,
        secret=sid,
        issued_at=iat,
        last_seen_at=seen,
    )
