"""Interfaz HTTP. Saldo, nivel e historial de la matrícula dentro del ámbito docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from app.api.dependencies import require_roles
from app.services.karma_level_service import KarmaLevelConfigurationError
from app.models import User

from app.schemas.karma_query import (
    KarmaSummaryRead,
    KarmaHistoryPage,
)

from app.services.karma_query_service import (
    get_karma_summary,
    get_karma_history,
    KarmaEnrollmentAccessError,
)


router = APIRouter(
    prefix="/api/teacher/enrollments",
    tags=["Profesorado - Consulta de Karma"],
)


@router.get(
    "/{enrollment_id}/karma-summary", summary="Consultar el resumen de karma del alumno",
    response_model=KarmaSummaryRead,
)
def karma_summary_endpoint(
    enrollment_id: int,
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Consulta el saldo de una matrícula autorizada.

    Entrada: enrollment_id."""

    try:
        return get_karma_summary(
            enrollment_id=enrollment_id,
            teacher_user_id=teacher.id,
        )

    except KarmaLevelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=f"Configuración de niveles incorrecta: {exc}") from None

    except KarmaEnrollmentAccessError:
        raise HTTPException(
            status_code=404,
            detail="La matrícula no existe o no está disponible",
        ) from None


@router.get(
    "/{enrollment_id}/karma-transactions", summary="Consultar el historial de karma del alumno",
    response_model=KarmaHistoryPage,
)
def karma_history_endpoint(
    enrollment_id: int,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Consulta el historial paginado del estudiante.

    Entrada: enrollment_id, offset, limit."""

    try:
        return get_karma_history(
            enrollment_id=enrollment_id,
            teacher_user_id=teacher.id,
            offset=offset,
            limit=limit,
        )

    except KarmaEnrollmentAccessError:
        raise HTTPException(
            status_code=404,
            detail="La matrícula no existe o no está disponible",
        ) from None
