"""Interfaz HTTP. Consultas administrativas de movimientos, saldos y eventos de auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU21, RF20, RF45, RNF06, BR11"""


from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_db,
    require_roles,
)

from app.models import (
    AuditLog,
    Enrollment,
    Group,
    KarmaTransaction,
    KarmaLevel,
    User,
)

from app.services.karma_level_service import KarmaLevelConfigurationError, find_karma_level

from app.schemas.admin_reports import (
    AdminKarmaPage,
    AuditLogPage,
    AuditLogRead,
)

from app.schemas.karma_query import (
    KarmaMovementRead,
    KarmaSummaryRead,
)


router = APIRouter(
    prefix="/api/admin",
    tags=["Administración - Consultas y supervisión"],
)


@router.get(
    "/karma-transactions", summary="Listar movimientos de karma",
    response_model=AdminKarmaPage,
)
def list_admin_karma_transactions(
    enrollment_id: int | None = Query(
        default=None, gt=0
    ),
    group_id: int | None = Query(
        default=None, gt=0
    ),
    student_id: int | None = Query(
        default=None, gt=0
    ),
    teacher_user_id: int | None = Query(
        default=None, gt=0
    ),
    behavior_id: int | None = Query(
        default=None, gt=0
    ),
    academic_year: str | None = Query(
        default=None,
        pattern=r"^[0-9]{4}-[0-9]{4}$",
    ),
    is_cancelled: bool | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta movimientos de todos los grupos y cursos.

    Entrada: enrollment_id, group_id, student_id, teacher_user_id, behavior_id, academic_year, is_cancelled, offset, limit."""

    statement = (
        select(KarmaTransaction)
        .join(
            Enrollment,
            KarmaTransaction.enrollment_id
            == Enrollment.id,
        )
        .join(
            Group,
            Enrollment.group_id == Group.id,
        )
    )

    if enrollment_id is not None:
        statement = statement.where(
            KarmaTransaction.enrollment_id
            == enrollment_id
        )

    if group_id is not None:
        statement = statement.where(
            Enrollment.group_id == group_id
        )

    if student_id is not None:
        statement = statement.where(
            Enrollment.student_id == student_id
        )

    if teacher_user_id is not None:
        statement = statement.where(
            KarmaTransaction.registered_by_user_id
            == teacher_user_id
        )

    if behavior_id is not None:
        statement = statement.where(
            KarmaTransaction.behavior_id
            == behavior_id
        )

    if academic_year is not None:
        statement = statement.where(
            Group.academic_year == academic_year
        )

    if is_cancelled is not None:
        statement = statement.where(
            KarmaTransaction.is_cancelled
            == is_cancelled
        )

    # Contar todos los registros filtrados.
    total = db.scalar(
        select(func.count())
        .select_from(
            statement.order_by(None).subquery()
        )
    )

    # Recuperar únicamente la página solicitada.
    movements = db.scalars(
        statement
        .order_by(
            KarmaTransaction.created_at.desc(),
            KarmaTransaction.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    ).all()

    return AdminKarmaPage(
        total=int(total or 0),
        offset=offset,
        limit=limit,
        items=[
            KarmaMovementRead.model_validate(m)
            for m in movements
        ],
    )


@router.get(
    "/karma-transactions/{transaction_id}", summary="Consultar un movimiento de karma",
    response_model=KarmaMovementRead,
)
def get_admin_karma_transaction(
    transaction_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta los detalles de un movimiento.

    Entrada: transaction_id."""

    transaction = db.get(
        KarmaTransaction,
        transaction_id,
    )

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="El movimiento no existe",
        )

    return transaction


@router.get(
    "/enrollments/{enrollment_id}/karma-summary", summary="Consultar el resumen de karma de una matrícula",
    response_model=KarmaSummaryRead,
)
def get_admin_karma_summary(
    enrollment_id: int,
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta el saldo de cualquier matrícula,
    incluso si es histórica o está inactiva.

    Entrada: enrollment_id."""

    enrollment = db.get(Enrollment, enrollment_id)

    if enrollment is None:
        raise HTTPException(
            status_code=404,
            detail="La matrícula no existe",
        )

    net_points, valid_count = db.execute(
        select(
            func.coalesce(
                func.sum(KarmaTransaction.points_applied),
                0,
            ),
            func.count(KarmaTransaction.id),
        ).where(
            KarmaTransaction.enrollment_id
            == enrollment_id,
            KarmaTransaction.is_cancelled.is_(False),
        )
    ).one()

    cancelled_count = db.scalar(
        select(func.count(KarmaTransaction.id))
        .where(
            KarmaTransaction.enrollment_id
            == enrollment_id,
            KarmaTransaction.is_cancelled.is_(True),
        )
    )

    net_points = int(net_points)
    current_karma = enrollment.initial_karma + net_points
    try:
        level = find_karma_level(current_karma, db.scalars(select(KarmaLevel)).all())
    except KarmaLevelConfigurationError as exc:
        raise HTTPException(status_code=503, detail=f"Configuración de niveles incorrecta: {exc}") from None

    return KarmaSummaryRead(
        enrollment_id=enrollment.id,
        group_id=enrollment.group_id,
        alias=enrollment.alias,
        initial_karma=enrollment.initial_karma,
        net_points=net_points,
        current_karma=current_karma,
        valid_movements=int(valid_count),
        cancelled_movements=int(cancelled_count or 0),
        level_name=level.name,
        level_indicator=level.visual_indicator,
        level_privileges=level.privileges,
    )


@router.get(
    "/audit-logs", summary="Consultar el registro de auditoría",
    response_model=AuditLogPage,
)
def list_admin_audit_logs(
    user_id: int | None = Query(
        default=None, gt=0
    ),
    action: str | None = Query(
        default=None, max_length=40
    ),
    entity_type: str | None = Query(
        default=None, max_length=80
    ),
    entity_id: int | None = Query(
        default=None, gt=0
    ),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(
        require_roles("ADMINISTRATOR")
    ),
    db: Session = Depends(get_db),
):
    """Consulta el historial de auditoría.

    Entrada: user_id, action, entity_type, entity_id, offset, limit."""

    statement = select(AuditLog)

    if user_id is not None:
        statement = statement.where(
            AuditLog.user_id == user_id
        )

    if action is not None:
        statement = statement.where(
            AuditLog.action == action
        )

    if entity_type is not None:
        statement = statement.where(
            AuditLog.entity_type == entity_type
        )

    if entity_id is not None:
        statement = statement.where(
            AuditLog.entity_id == entity_id
        )

    total = db.scalar(
        select(func.count())
        .select_from(
            statement.order_by(None).subquery()
        )
    )

    events = db.scalars(
        statement
        .order_by(AuditLog.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    return AuditLogPage(
        total=int(total or 0),
        offset=offset,
        limit=limit,
        items=[
            AuditLogRead.model_validate(event)
            for event in events
        ],
    )
