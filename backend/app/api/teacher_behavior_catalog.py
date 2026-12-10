"""Interfaz HTTP. Consulta docente del catálogo activo para seleccionar la conducta de un movimiento.

Catálogo de conductas activas disponible exclusivamente para profesorado.

No se reutiliza la ruta administrativa, que tiene otros permisos.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU05, RF07, RF05, BR09"""
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models import KarmaBehavior


router = APIRouter(
    prefix="/api/teacher",
    tags=["Profesorado"],
    dependencies=[Depends(require_roles("TEACHER"))],
)


class TeacherBehaviorRead(BaseModel):
    """Datos de una conducta activa que el docente puede seleccionar al registrar karma.

    Campos: id, name, type, points."""
    id: int
    name: str
    type: Literal["POSITIVE", "NEGATIVE"]
    points: int


@router.get(
    "/behaviors",
    response_model=list[TeacherBehaviorRead],
    summary="Listar las conductas activas disponibles para registrar Karma",
)
def list_teacher_behaviors(db: Session = Depends(get_db)) -> list[TeacherBehaviorRead]:
    """Listar las conductas activas disponibles para registrar Karma.

    Devuelve list[TeacherBehaviorRead]."""
    behaviors = db.scalars(
        select(KarmaBehavior)
        .where(KarmaBehavior.is_active.is_(True))
        .order_by(KarmaBehavior.type.desc(), KarmaBehavior.name, KarmaBehavior.id)
    ).all()
    return [
        TeacherBehaviorRead(
            id=behavior.id,
            name=behavior.name,
            type=behavior.type,
            points=behavior.points,
        )
        for behavior in behaviors
    ]
