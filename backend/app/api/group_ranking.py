"""Interfaz HTTP. Clasificación del grupo, posiciones compartidas y visibilidad según rol y modo proyector.

WF07 / CU13: clasificación segura por grupo y en modo proyector.

Las respuestas omiten los identificadores de estudiantes y matrículas, así como
las direcciones de correo. La seudonimización se realiza antes de construir el JSON.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU13, RF24, RF25, RF26, RF27, RF42, BR17, BR18, BR19, RNF17"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.services.karma_level_service import (
    KarmaLevelConfigurationError, find_karma_level, validate_level_coverage,
)
from app.models import (
    Enrollment, Group, KarmaLevel, KarmaTransaction, Student,
    SystemSettings, TeachingAssignment, User,
)

router = APIRouter(prefix="/api/rankings", tags=["Clasificación del grupo"])


class RankingGroup(BaseModel):
    """Identificación pública de un grupo disponible para la clasificación.

    Campos: id, name, academic_year."""
    id: int
    name: str
    academic_year: str


class RankingEntry(BaseModel):
    """Fila de clasificación con posición, saldo, nivel e identidad según la visibilidad autorizada.

    Campos: position, display_name, alias, points, level_name, visual_indicator."""
    position: int
    display_name: str
    alias: str
    points: int
    level_name: str | None = None
    visual_indicator: str | None = None


class RankingData(BaseModel):
    """Clasificación de un grupo con el modo de visibilidad y las entradas ordenadas.

    Campos: group, visibility, projector, entries."""
    group: RankingGroup
    visibility: str  # NOMINAL o PSEUDONYMIZED. Nunca DISABLED.
    projector: bool
    entries: list[RankingEntry]


def _error(status: int, message: str) -> None:
    """Interrumpe la operación con el estado HTTP y el mensaje indicados.

    Entrada: status, message."""
    raise HTTPException(status_code=status, detail=message)


def _settings(db: Session) -> SystemSettings:
    """Lee la configuración global y rechaza una clasificación desactivada o con un modo desconocido.

    Devuelve SystemSettings."""
    config = db.get(SystemSettings, 1)
    if config is None:
        _error(503, "No se ha configurado el curso académico actual.")
    if config.ranking_mode == "DISABLED":
        _error(403, "Administración ha desactivado la clasificación.")
    if config.ranking_mode not in {"NOMINAL", "PSEUDONYMIZED"}:
        _error(503, "El modo global de clasificación no es válido.")
    return config


def competition_positions(scores: list[int]) -> list[int]:
    """Para puntuaciones en orden descendente: 1, 2, 2, 4.

    Entrada: scores.
    Devuelve list[int]."""
    positions: list[int] = []
    previous: int | None = None
    for index, score in enumerate(scores, start=1):
        positions.append(index if previous != score else positions[-1])
        previous = score
    return positions


def _authorized_group(db: Session, group_id: int, account: User, current_year: str) -> Group:
    """Resuelve el grupo del curso indicado y verifica el ámbito de la cuenta que lo solicita.

    Entrada: group_id, current_year.
    Devuelve Group."""
    group = db.get(Group, group_id)
    # Todos los grupos de cursos anteriores quedan fuera de la clasificación actual.
    if group is None or group.academic_year != current_year:
        _error(404, "El grupo no está disponible en el curso actual.")
    if account.role == "TEACHER":
        assigned = db.scalar(
            select(TeachingAssignment.id).where(
                TeachingAssignment.group_id == group_id,
                TeachingAssignment.teacher_user_id == account.id,
                TeachingAssignment.is_active.is_(True),
            )
        )
        if assigned is None:
            _error(403, "No tienes una asignación docente activa en este grupo.")
    elif account.role != "ADMINISTRATOR":
        _error(403, "Permisos insuficients.")
    return group


def _current_student_group(db: Session, account: User, current_year: str) -> Group:
    """Resuelve el grupo actual mediante la cuenta vinculada y su matrícula activa.

    Entrada: current_year.
    Devuelve Group."""
    student = db.scalar(select(Student).where(Student.user_id == account.id))
    if student is None:
        _error(403, "Tu cuenta no está vinculada a un alumno.")
    group_ids = db.scalars(
        select(Enrollment.group_id)
        .join(Group, Group.id == Enrollment.group_id)
        .where(
            Enrollment.student_id == student.id,
            Enrollment.is_active.is_(True),
            Group.academic_year == current_year,
        )
    ).all()
    if not group_ids:
        _error(403, "No tienes una matrícula activa en el curso actual.")
    if len(group_ids) != 1:
        _error(409, "Hay varias matrículas activas. Contacta con administración.")
    group = db.get(Group, group_ids[0])
    if group is None:
        _error(404, "El grupo actual no está disponible.")
    return group


def _level_for(points: int, levels: list[KarmaLevel]) -> KarmaLevel:
    """Selecciona el nivel cuyo intervalo contiene la puntuación.

    Entrada: points, levels.
    Devuelve KarmaLevel."""
    return find_karma_level(points, levels)


def _ranking(db: Session, group: Group, *, nominal: bool, projector: bool) -> RankingData:
    # El alumnado sin matrícula activa queda fuera de la clasificación.
    """Ordena las matrículas por puntuación, asigna posiciones compartidas y selecciona los campos visibles.

    Entrada: group, nominal, projector.
    Devuelve RankingData."""
    records = db.execute(
        select(Enrollment, Student)
        .join(Student, Student.id == Enrollment.student_id)
        .where(Enrollment.group_id == group.id, Enrollment.is_active.is_(True))
    ).all()
    enrollment_ids = [enrollment.id for enrollment, _ in records]
    sums: dict[int, int] = {}
    if enrollment_ids:
        sums = {
            int(enrollment_id): int(total or 0)
            for enrollment_id, total in db.execute(
                select(KarmaTransaction.enrollment_id, func.sum(KarmaTransaction.points_applied))
                .where(
                    KarmaTransaction.enrollment_id.in_(enrollment_ids),
                    KarmaTransaction.is_cancelled.is_(False),
                )
                .group_by(KarmaTransaction.enrollment_id)
            )
        }
    try:
        levels = validate_level_coverage(db.scalars(select(KarmaLevel)).all())
    except KarmaLevelConfigurationError as exc:
        _error(503, f"Revisa los niveles de karma: {exc}")
    ordered = sorted(
        (
            (int(enrollment.initial_karma) + sums.get(enrollment.id, 0), enrollment, student)
            for enrollment, student in records
        ),
        key=lambda item: (-item[0], item[1].alias.casefold(), item[1].id),
    )
    positions = competition_positions([item[0] for item in ordered])
    entries = []
    for (points, enrollment, student), position in zip(ordered, positions):
        level = _level_for(points, levels)
        # Nunca devuelve Student.id, Enrollment.id, User.id, NIA ni correo electrónico.
        alias = enrollment.alias
        civil_name = f"{student.first_name} {student.last_name}".strip()
        entries.append(RankingEntry(
            position=position,
            display_name=civil_name if nominal else alias,
            alias=alias,
            points=points,
            level_name=level.name if level else None,
            visual_indicator=level.visual_indicator if level else None,
        ))
    return RankingData(
        group=RankingGroup(id=group.id, name=group.name, academic_year=group.academic_year),
        visibility="NOMINAL" if nominal else "PSEUDONYMIZED",
        projector=projector,
        entries=entries,
    )


def _no_cache(response: Response) -> None:
    """Marca la respuesta de clasificación para impedir que se almacenen datos personales en caché."""
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"


@router.get("/available-groups", summary="Consultar los grupos disponibles", response_model=list[RankingGroup])
def available_groups(
    response: Response,
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("TEACHER", "ADMINISTRATOR")),
):
    """Consultar los grupos disponibles."""
    _no_cache(response)
    config = _settings(db)
    statement = select(Group).where(Group.academic_year == config.current_academic_year)
    if account.role == "TEACHER":
        statement = statement.where(
            Group.id.in_(
                select(TeachingAssignment.group_id).where(
                    TeachingAssignment.teacher_user_id == account.id,
                    TeachingAssignment.is_active.is_(True),
                )
            )
        )
    groups = db.scalars(statement.order_by(Group.name, Group.id)).all()
    return [RankingGroup(id=g.id, name=g.name, academic_year=g.academic_year) for g in groups]


@router.get("/my-group", summary="Consultar la clasificación del grupo del alumno", response_model=RankingData)
def student_ranking(
    response: Response,
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("STUDENT")),
):
    """Consultar la clasificación del grupo del alumno."""
    _no_cache(response)
    config = _settings(db)
    group = _current_student_group(db, account, config.current_academic_year)
    return _ranking(db, group, nominal=False, projector=False)


@router.get("/groups/{group_id}/projector", summary="Consultar la clasificación en modo proyector", response_model=RankingData)
def projector_ranking(
    response: Response,
    group_id: int = Path(ge=1),
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("TEACHER", "ADMINISTRATOR")),
):
    """Consultar la clasificación en modo proyector.

    Entrada: group_id."""
    _no_cache(response)
    config = _settings(db)
    group = _authorized_group(db, group_id, account, config.current_academic_year)
    # El nombre real nunca se puede consultar desde el modo proyector.
    # BR19 y RNF17. La proyección fuerza alias incluso en un centro configurado en modo nominal.
    return _ranking(db, group, nominal=False, projector=True)


@router.get("/groups/{group_id}", summary="Consultar la clasificación del grupo", response_model=RankingData)
def group_ranking(
    response: Response,
    group_id: int = Path(ge=1),
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("TEACHER", "ADMINISTRATOR")),
):
    """Consultar la clasificación del grupo.

    Entrada: group_id."""
    _no_cache(response)
    config = _settings(db)
    group = _authorized_group(db, group_id, account, config.current_academic_year)
    return _ranking(db, group, nominal=config.ranking_mode == "NOMINAL", projector=False)
