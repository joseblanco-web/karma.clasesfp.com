"""Interfaz HTTP. Obtención de la cuenta autenticada y control de rol y cambio obligatorio de contraseña.

Dependencias de acceso para FastAPI.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU03, RF02, RF38, RNF04, BR21"""

from time import time

from fastapi import Depends, HTTPException, Request, Response, Security
from fastapi.security import APIKeyCookie
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import User
from app.security.session_cookie import (
    SESSION_ABSOLUTE_SECONDS,
    SESSION_COOKIE_NAME,
    create_session,
    read_session,
)
from app.services.session_service import get_valid_user_session

karma_session_cookie = APIKeyCookie(
    name=SESSION_COOKIE_NAME,
    scheme_name="KarmaSession",
    description="Cookie firmada de sesión de Karma FPGB",
    auto_error=False,
)

def get_db():
    """Proporciona una sesión de base de datos."""
    with SessionLocal() as db:
        yield db


def get_session_user(db: Session, auth_cookie: str | None) -> tuple[User, int, str]:
    """Valida la sesión sin renovar su actividad."""
    token = auth_cookie
    session_data = read_session(token) if token else None

    if session_data is None:
        raise HTTPException(401, detail="Sesión no válida o caducada")

    user = db.get(User, session_data.user_id)
    if (
        user is None
        or not user.is_active
        or user.session_version != session_data.session_version
    ):
        raise HTTPException(401, detail="Sesión no válida o caducada")

    persisted = get_valid_user_session(
        db,
        user_id=user.id,
        secret=session_data.secret,
        issued_at=session_data.issued_at,
    )
    if persisted is None:
        raise HTTPException(401, detail="Sesión no válida o caducada")

    return user, session_data.issued_at, session_data.secret


def require_metrics_admin(
    db: Session = Depends(get_db),
    auth_cookie: str | None = Security(karma_session_cookie),
) -> None:
    """Restringe el sondeo automático a administradores con sesión vigente."""
    user, _, _ = get_session_user(db, auth_cookie)
    if user.role != "ADMINISTRATOR" or user.must_change_password:
        raise HTTPException(403, detail="Permisos insuficientes")


def get_authenticated_user(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    auth_cookie: str | None = Security(karma_session_cookie),
) -> User:
    """Valida la sesión y renueva la actividad para las operaciones normales."""
    user, issued_at, secret = get_session_user(db, auth_cookie)

    # Renovar actividad sin extender las ocho horas absolutas.
    refreshed = create_session(
        user_id=user.id,
        session_version=user.session_version,
        secret=secret,
        issued_at=issued_at,
    )
    remaining = max(1, min(
        SESSION_ABSOLUTE_SECONDS,
        issued_at + SESSION_ABSOLUTE_SECONDS - int(time()),
    ))
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=refreshed,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=remaining,
        path="/api",
    )
    response.headers["Cache-Control"] = "no-store"
    return user


def require_ready_user(
    user: User = Depends(get_authenticated_user),
) -> User:
    """Exige que la cuenta autenticada haya completado el cambio obligatorio de contraseña.

    Devuelve User."""
    if user.must_change_password:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "PASSWORD_CHANGE_REQUIRED",
                "message": "Debes cambiar tu contraseña",
            },
        )
    return user


def require_roles(*roles: str):
    """Construye la dependencia de FastAPI que comprueba los roles permitidos en la ruta."""
    allowed_roles = frozenset(roles)
    if not allowed_roles:
        raise ValueError("Debe indicarse al menos un rol")

    def check_role(
        user: User = Depends(require_ready_user),
    ) -> User:
        """Devuelve la cuenta si su rol está autorizado o interrumpe la petición.

        Devuelve User."""
        if user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Permisos insuficientes")
        return user

    return check_role
