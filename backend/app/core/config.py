"""Carga de parámetros de ejecución y secretos del entorno.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF01, RNF04"""


from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Parámetros que el proceso carga y valida al iniciar el backend.

    Campos: session_secret, session_cookie_port, cookie_secure, allowed_origins."""
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_prefix="KARMA_",
        extra="ignore",
    )

    session_secret: SecretStr = Field(min_length=32)
    session_cookie_port: int | None = Field(default=None, ge=1, le=65535)
    cookie_secure: bool = False

    allowed_origins: str = (
        "http://localhost:8000,"
        "http://127.0.0.1:8000"
    )

settings = Settings()
