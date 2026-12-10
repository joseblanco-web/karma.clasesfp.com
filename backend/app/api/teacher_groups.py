"""Interfaz HTTP. Selección de grupos, alumnado, resumen de karma e historial exportable.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU04, CU08, CU09, RF21, RF23, RF27, RF44, BR06, BR07"""

from datetime import date


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
)

from app.api.dependencies import require_roles
from app.services.karma_level_service import KarmaLevelConfigurationError
from app.models import User

from app.schemas.teacher_group import (
    TeacherGroupRead,
    TeacherGroupStudentRead,
)

from app.services.teacher_group_service import (
    get_teacher_groups,
    get_teacher_group_students,
    TeacherGroupNotAvailableError,
)


router = APIRouter(
    prefix="/api/teacher/groups",
    tags=["Profesorado - Grupos y alumnado"],
)


@router.get(
    "", summary="Consultar mis grupos",
    response_model=list[TeacherGroupRead],
)
def list_my_groups(
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Grupos asignados al profesor autenticado.

    PEC2: CU04, RF27, RF33, BR06."""

    return get_teacher_groups(
        teacher_user_id=teacher.id,
    )


@router.get(
    "/{group_id}/students", summary="Consultar el alumnado de mi grupo",
    response_model=list[TeacherGroupStudentRead],
)
def list_my_group_students(
    group_id: int = Path(gt=0),
    teacher: User = Depends(
        require_roles("TEACHER")
    ),
):
    """Alumnado y saldo de un grupo autorizado.

    PEC2: CU04, RF21, BR06.
    Entrada: group_id."""

    try:
        return get_teacher_group_students(
            group_id=group_id,
            teacher_user_id=teacher.id,
        )

    except TeacherGroupNotAvailableError:
        raise HTTPException(
            status_code=404,
            detail=(
                "El grupo no existe "
                "o no está disponible"
            ),
        ) from None
    except KarmaLevelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=f"Configuración de niveles incorrecta: {exc}") from None


from app.schemas.teacher_group import TeacherGroupSummaryRead
from app.services.teacher_group_summary_service import get_teacher_group_summary


@router.get("/{group_id}/summary", summary="Consultar el resumen del grupo", response_model=TeacherGroupSummaryRead)
def group_summary_endpoint(
    group_id: int = Path(gt=0),
    teacher: User = Depends(require_roles("TEACHER")),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
):
    """Consulta el resumen de karma del grupo docente.

    PEC2: CU08, RF23.
    Entrada: group_id, start_date, end_date."""
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(status_code=422, detail="La fecha inicial no puede ser posterior a la final.")
    try:
        return get_teacher_group_summary(group_id, teacher.id, start_date, end_date)
    except TeacherGroupNotAvailableError:
        raise HTTPException(status_code=404, detail="El grupo no existe o no está disponible") from None
    except KarmaLevelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=f"Configuración de niveles incorrecta: {exc}") from None


from fastapi.responses import Response
from app.services.group_history_export_service import export_group_history


@router.get("/{group_id}/karma-history.csv", summary="Exportar el historial de karma del grupo", responses={200: {"content": {"text/csv": {}}}})
def export_group_karma_history_endpoint(
    group_id: int = Path(gt=0),
    teacher: User = Depends(require_roles("TEACHER")),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
):
    """Descarga el historial completo o filtrado, incluidos los movimientos anulados.

    PEC2: CU09, RF44, RNF05.
    Entrada: group_id, start_date, end_date."""
    if start_date is not None and end_date is not None and start_date > end_date:
        raise HTTPException(status_code=422, detail="La fecha inicial no puede ser posterior a la final.")
    try:
        csv_data = export_group_history(group_id, teacher.id, start_date, end_date)
    except TeacherGroupNotAvailableError:
        raise HTTPException(status_code=404, detail="El grupo no existe o no está disponible") from None
    return Response(
        content=csv_data.encode("utf-8-sig"),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="karma-grupo-{group_id}.csv"',
            "Cache-Control": "no-store, private",
            "X-Content-Type-Options": "nosniff",
        },
    )
