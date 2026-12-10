"""Selección y limpieza de sesiones caducadas según el periodo de retención.

Limpieza de sesiones caducadas que conserva las sesiones vigentes.

El código que llama a estas funciones se encarga de confirmar la transacción.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.7, 2.8 | RNF04"""

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import UserSession


def cleanup_expired_sessions(
    db: Session,
    *,
    cutoff: int,
    apply: bool = False,
) -> int:
    """Cuenta por defecto las sesiones con expires_at <= cutoff o las elimina si se solicita.

    El parámetro cutoff es una marca de tiempo Unix en segundos (UTC).
    Conserva las sesiones vigentes, incluidas las revocadas.
    """
    if type(cutoff) is not int or cutoff < 0:
        raise ValueError("cutoff debe ser un entero Unix UTC no negativo")

    condition = UserSession.expires_at <= cutoff

    if not apply:
        return int(
            db.scalar(
                select(func.count(UserSession.id)).where(condition)
            ) or 0
        )

    result = db.execute(delete(UserSession).where(condition))
    return int(result.rowcount or 0)
