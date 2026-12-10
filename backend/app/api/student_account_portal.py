"""Interfaz HTTP. Vinculación de cuenta, consulta del karma propio y modificación del alias de la matrícula activa.

Karma FPGB 36.1: vinculación de cuentas del alumnado y consultas personales.

Las consultas personales resuelven la matrícula a partir de la cuenta autenticada.
El administrador vincula la cuenta; el estudiante cambia su propio alias. Ambas escrituras comprueban el origen y registran auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU11, CU12, CU16, RF16, RF17, RF28, RF29, RF30, BR08, BR15, BR16"""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_roles
from app.models import AuditLog, Enrollment, Group, KarmaLevel, KarmaTransaction, Student, SystemSettings, User
from app.services.karma_level_service import (
    KarmaLevelConfigurationError, find_karma_level, find_next_karma_level,
)

router = APIRouter(tags=["Portal del alumnado y vinculación de cuentas"])


class StudentAccountLink(BaseModel):
    """Identificador de la cuenta que se desea vincular. Un valor nulo solicita la desvinculación.

    Campos: user_id."""
    user_id: int | None = Field(default=None, gt=0)


def api_error(status: int, msg: str) -> None:
    """Interrumpe la operación con el estado HTTP y el mensaje indicados.

    Entrada: status, msg."""
    raise HTTPException(status_code=status, detail=msg)


def utc_now() -> str:
    """Devuelve la hora UTC con microsegundos en el formato utilizado por SQLite.

    Devuelve str."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


@router.put(
    "/api/admin/students/{student_id}/account",
    dependencies=[Depends(check_request_origin)],
    summary="Vincular, sustituir o desvincular la cuenta de un alumno",
)
def link_account(
    student_id: int,
    payload: StudentAccountLink,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("ADMINISTRATOR")),
):
    """Vincular, sustituir o desvincular la cuenta de un alumno.

    PEC2: CU16, RF04.
    Entrada: student_id, payload.
    Confirma la transacción en esta operación."""
    student = db.get(Student, student_id)
    if student is None:
        api_error(404, "Este alumno no existe.")

    if payload.user_id is not None:
        account = db.get(User, payload.user_id)
        if account is None or account.role != "STUDENT":
            api_error(422, "Selecciona una cuenta con el rol de estudiante.")
        if not account.is_active:
            api_error(422, "Activa primero la cuenta del estudiante.")
        other = db.scalar(select(Student.id).where(
            Student.user_id == account.id,
            Student.id != student_id,
        ))
        if other is not None:
            api_error(409, "Esta cuenta ya está asociada a otro alumno.")

    prior_id = student.user_id
    if prior_id == payload.user_id:
        return {"student_id": student.id, "user_id": student.user_id, "changed": False}

    student.user_id = payload.user_id
    db.add(AuditLog(
        user_id=admin.id,
        action="UPDATE",
        entity_type="Student",
        entity_id=student.id,
        created_at=utc_now(),
        old_values={"user_id": prior_id},
        new_values={"user_id": payload.user_id},
    ))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        api_error(409, "No se ha podido vincular la cuenta. Ya está en uso o hay un conflicto de datos.")
    return {"student_id": student.id, "user_id": payload.user_id, "changed": True}


def own_enrollment(db: Session, account: User) -> Enrollment:
    """Resuelve la matrícula activa de la cuenta en el curso actual y rechaza resultados ausentes o ambiguos.

    PEC2: CU11, RF17.
    Devuelve Enrollment."""
    student = db.scalar(select(Student).where(Student.user_id == account.id))
    if student is None:
        api_error(404, "Tu cuenta aún no está vinculada a ningún alumno. Contacta con administración.")

    settings = db.get(SystemSettings, 1)
    if settings is None:
        api_error(503, "Falta configurar el curso académico actual.")

    enrollment_list = db.scalars(
        select(Enrollment)
        .join(Group, Enrollment.group_id == Group.id)
        .where(
            Enrollment.student_id == student.id,
            Enrollment.is_active.is_(True),
            Group.is_active.is_(True),
            Group.academic_year == settings.current_academic_year,
        )
    ).all()
    if not enrollment_list:
        api_error(404, "No tienes una matrícula activa en el curso académico actual.")
    if len(enrollment_list) != 1:
        api_error(409, "Tienes varias matrículas activas en este curso. Contacta con administración para revisarlas.")
    return enrollment_list[0]


def current_balance(db: Session, enrollment: Enrollment) -> int:
    """Suma al saldo inicial los puntos aplicados de los movimientos que siguen activos.

    PEC2: CU11, RF11, BR08.
    Entrada: enrollment.
    Devuelve int."""
    movement_sum = db.scalar(
        select(func.coalesce(func.sum(KarmaTransaction.points_applied), 0))
        .where(
            KarmaTransaction.enrollment_id == enrollment.id,
            KarmaTransaction.is_cancelled.is_(False),
        )
    )
    return int(enrollment.initial_karma) + int(movement_sum or 0)


def level_dict(level: KarmaLevel) -> dict:
    """Convierte un nivel en los campos públicos que consume la ficha del alumno.

    Entrada: level.
    Devuelve dict."""
    return {
        "id": level.id,
        "name": level.name,
        "description": level.description,
        "min_points": level.min_points,
        "max_points": level.max_points,
        "visual_indicator": level.visual_indicator,
        "privileges": level.privileges,
    }


@router.get("/api/student/me/karma-summary", summary="Consultar el karma del alumno autenticado")
def my_karma_summary(
    response: Response,
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("STUDENT")),
):
    """Consultar el karma del alumno autenticado.

    PEC2: CU11, RF16, RF17, BR08, BR13."""
    response.headers["Cache-Control"] = "no-store"
    enrollment = own_enrollment(db, account)
    balance = current_balance(db, enrollment)
    levels = db.scalars(select(KarmaLevel)).all()
    try:
        current_level = find_karma_level(balance, levels)
        next_level = find_next_karma_level(balance, levels)
    except KarmaLevelConfigurationError as exc:
        api_error(503, f"Revisa la configuración de los niveles: {exc}")
    group = db.get(Group, enrollment.group_id)
    return {
        "enrollment": {
            "id": enrollment.id,
            "group_id": enrollment.group_id,
            "group_name": group.name if group else None,
            "alias": enrollment.alias,
            "initial_karma": enrollment.initial_karma,
        },
        "alias": enrollment.alias,
        "initial_karma": enrollment.initial_karma,
        "current_karma": balance,
        "level": level_dict(current_level),
        "next_level": level_dict(next_level) if next_level else None,
    }


@router.get("/api/student/me/karma-transactions", summary="Consultar el historial de karma del alumno autenticado")
def my_karma_transactions(
    response: Response,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("STUDENT")),
):
    """Consultar el historial de karma del alumno autenticado.

    PEC2: CU11, RF16, RF17.
    Entrada: limit, offset."""
    response.headers["Cache-Control"] = "no-store"
    enrollment = own_enrollment(db, account)
    total = db.scalar(select(func.count(KarmaTransaction.id)).where(KarmaTransaction.enrollment_id == enrollment.id)) or 0
    rows = db.scalars(select(KarmaTransaction).where(KarmaTransaction.enrollment_id == enrollment.id)
                      .order_by(KarmaTransaction.occurred_at.desc(), KarmaTransaction.id.desc())
                      .offset(offset).limit(limit)).all()
    return {
        "items": [{
            "id": row.id,
            "behavior_name_applied": row.behavior_name_applied,
            "points_applied": row.points_applied,
            "occurred_at": row.occurred_at,
            "created_at": row.created_at,
            "is_cancelled": row.is_cancelled,
        } for row in rows],
        "total": int(total),
        "offset": offset,
        "limit": limit,
        "paginated": offset > 0 or int(total) > len(rows),
    }


class StudentAliasUpdate(BaseModel):
    """CU12 — Alias propuesto y alias que vio el alumno antes del cambio."""

    model_config = ConfigDict(extra="forbid")

    expected_alias: str = Field(min_length=3, max_length=20, pattern=r"^[A-Za-z0-9]{3,20}$")
    alias: str = Field(min_length=3, max_length=20, pattern=r"^[A-Za-z0-9]{3,20}$")

    @field_validator("expected_alias", "alias", mode="before")
    @classmethod
    def strip_alias(cls, value):
        """Elimina espacios exteriores antes de comprobar el formato del alias.

        Entrada: value."""
        return value.strip() if isinstance(value, str) else value


class StudentAliasResult(BaseModel):
    """Alias que queda en la matrícula e indicador de si se modificó.

    Campos: alias, changed."""
    alias: str
    changed: bool


@router.patch(
    "/api/student/me/alias",
    response_model=StudentAliasResult,
    dependencies=[Depends(check_request_origin)],
    summary="CU12 — Cambiar el alias de la matrícula activa del alumno autenticado",
)
def change_own_alias(
    payload: StudentAliasUpdate,
    response: Response,
    db: Session = Depends(get_db),
    account: User = Depends(require_roles("STUDENT")),
):
    """CU12 — Cambiar el alias de la matrícula activa del alumno autenticado.

    PEC2: CU12, RF28, RF29, RF30, BR15, BR16.
    Entrada: payload.
    Confirma la transacción en esta operación."""
    response.headers["Cache-Control"] = "no-store"
    enrollment = own_enrollment(db, account)
    previous = enrollment.alias

    # Control de concurrencia optimista: el cliente debe conocer la versión que ha leído.
    if previous != payload.expected_alias:
        api_error(409, "El alias ha cambiado. Actualiza la ficha y vuelve a intentarlo.")
    if previous == payload.alias:
        return StudentAliasResult(alias=previous, changed=False)

    # UPDATE condicional para evitar sobrescribir cambios simultáneos.
    # BINARY es necesario porque la restricción de unicidad de la columna alias usa NOCASE.
    try:
        result = db.execute(
            update(Enrollment)
            .where(
                Enrollment.id == enrollment.id,
                Enrollment.is_active.is_(True),
                Enrollment.alias.collate("BINARY") == payload.expected_alias,
            )
            .values(alias=payload.alias)
        )
        if result.rowcount != 1:
            db.rollback()
            api_error(409, "La matrícula o el alias han cambiado. Actualiza la ficha.")

        db.add(AuditLog(
            user_id=account.id,
            action="UPDATE",
            entity_type="Enrollment",
            entity_id=enrollment.id,
            created_at=utc_now(),
            old_values={"alias": previous},
            new_values={"alias": payload.alias},
        ))
        db.commit()
    except IntegrityError:
        db.rollback()
        api_error(409, "Este alias ya está en uso en el grupo. Elige otro.")

    return StudentAliasResult(alias=payload.alias, changed=True)
