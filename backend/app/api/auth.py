"""Interfaz HTTP. Inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada.

Endpoints de autenticación y control de sesión individual.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21"""

from datetime import datetime, timezone
from time import time
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    Request,
    Response,
    status,
    Security
)
from sqlalchemy.orm import Session

from app.api.dependencies import get_authenticated_user, get_db, karma_session_cookie
from app.core.config import settings
from app.db.session import SessionLocal
from app.models import AuditLog, User
from app.schemas.auth import ChangePasswordRequest, LoginRequest
from app.schemas.user import UserRead
from app.security.passwords import hash_password, verify_password
from app.security.session_cookie import (
    SESSION_ABSOLUTE_SECONDS,
    SESSION_COOKIE_NAME,
    create_session,
    read_session,
)
from app.services.auth_service import authenticate_user
from app.services.session_service import (
    create_user_session,
    get_valid_user_session,
    revoke_user_session,
)

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])


def check_request_origin(
    request: Request,
    x_karma_request: Annotated[
        str | None, Header(alias="X-Karma-Request")
    ] = None,
):
    """Comprueba la cabecera de petición y el origen del navegador.

    Entrada: x_karma_request."""
    allowed = {
        origin.strip().rstrip("/")
        for origin in settings.allowed_origins.split(",")
        if origin.strip()
    }
    origin = request.headers.get("origin")
    fetch_site = request.headers.get("sec-fetch-site")

    if x_karma_request != "1":
        raise HTTPException(403, detail="Falta la cabecera X-Karma-Request: 1")
    if origin is not None and origin not in allowed:
        raise HTTPException(403, detail="Origen no autorizado")
    if fetch_site == "cross-site":
        raise HTTPException(403, detail="Petición entre sitios no autorizada")


def set_session_cookie(response: Response, token: str):
    """Adjunta a la respuesta la cookie que contiene el identificador de sesión firmado.

    Entrada: token."""
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=SESSION_ABSOLUTE_SECONDS,
        path="/api",
    )


@router.post(
    "/login", summary="Iniciar sesión",
    response_model=UserRead,
    dependencies=[Depends(check_request_origin)],
)
def login(
    credentials: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Autentica y crea una fila UserSession por inicio de sesión.

    PEC2: CU01, RF01, RF02.
    Entrada: credentials.
    Confirma la transacción en esta operación."""
    user = authenticate_user(
        db,
        str(credentials.email),
        credentials.password.get_secret_value(),
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
        )

    issued = create_user_session(db, user_id=user.id)
    # Nunca entregar un token de una sesión no confirmada en SQLite.
    db.commit()

    token = create_session(
        user_id=user.id,
        session_version=user.session_version,
        secret=issued.secret,
        issued_at=issued.issued_at,
    )
    set_session_cookie(response, token)
    response.headers["Cache-Control"] = "no-store"
    return user


@router.get("/me", summary="Consultar la cuenta autenticada", response_model=UserRead)
def me(user: User = Depends(get_authenticated_user)):
    """Devuelve la cuenta resuelta por la dependencia de autenticación."""
    return user


@router.post(
    "/logout", summary="Cerrar sesión",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(check_request_origin)],
)
def logout(request: Request) -> Response:
    """Revoca solo la cookie actual; es idempotente.

    PEC2: CU02, RF35.
    Devuelve Response.
    Confirma la transacción en esta operación."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    session_data = read_session(token) if token else None

    if session_data is not None:
        with SessionLocal() as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            user = db.get(User, session_data.user_id)
            if (
                user is not None
                and user.is_active
                and user.session_version == session_data.session_version
                and get_valid_user_session(
                    db,
                    user_id=user.id,
                    secret=session_data.secret,
                    issued_at=session_data.issued_at,
                ) is not None
            ):
                revoke_user_session(
                    db, user_id=user.id, secret=session_data.secret
                )
                db.commit()

    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/api",
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@router.post(
    "/change-password", summary="Cambiar la contraseña",
    response_model=UserRead,
    dependencies=[Depends(check_request_origin)],
)
def change_password(
    data: ChangePasswordRequest,
    request: Request,
    response: Response,
    auth_cookie: str | None = Security(karma_session_cookie),
):
    """Cambia credenciales e invalida todas las sesiones anteriores.

    PEC2: CU03, RF36, RF38, BR21.
    Entrada: data, auth_cookie.
    Confirma la transacción en esta operación."""
    token = auth_cookie
    session_data = read_session(token) if token else None
    if session_data is None:
        raise HTTPException(401, detail="Sesión no válida o caducada")

    current_password = data.current_password.get_secret_value()
    new_password = data.new_password.get_secret_value()
    if current_password == new_password:
        raise HTTPException(400, detail="La nueva contraseña debe ser diferente")

    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        user = db.get(User, session_data.user_id)
        if (
            user is None
            or not user.is_active
            or user.session_version != session_data.session_version
            or get_valid_user_session(
                db,
                user_id=session_data.user_id,
                secret=session_data.secret,
                issued_at=session_data.issued_at,
            ) is None
        ):
            raise HTTPException(401, detail="Sesión no válida o caducada")

        if not verify_password(current_password, user.password_hash):
            raise HTTPException(400, detail="Contraseña actual incorrecta")

        previous_version = user.session_version
        previous_change_required = user.must_change_password
        old_values = {"session_version": previous_version}
        new_values = {"session_version": previous_version + 1}
        if previous_change_required:
            old_values["must_change_password"] = True
            new_values["must_change_password"] = False

        user.password_hash = hash_password(new_password)
        user.must_change_password = False
        user.session_version += 1

        # Revoca la sesión actual; session_version invalida además las demás.
        revoke_user_session(
            db, user_id=user.id, secret=session_data.secret
        )
        issued = create_user_session(db, user_id=user.id)

        db.add(AuditLog(
            user_id=user.id,
            action="UPDATE",
            entity_type="User",
            entity_id=user.id,
            created_at=datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%S.%fZ"
            ),
            old_values=old_values,
            new_values=new_values,
        ))
        db.commit()

        new_token = create_session(
            user_id=user.id,
            session_version=user.session_version,
            secret=issued.secret,
            issued_at=issued.issued_at,
        )
        set_session_cookie(response, new_token)
        response.headers["Cache-Control"] = "no-store"
        return user
