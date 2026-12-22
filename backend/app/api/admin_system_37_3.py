"""Interfaz HTTP. Curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación.

Consulta y edición controlada de las preferencias globales sin avanzar el curso académico.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU20, RF34, RF42, BR07, BR18, BR20, RNF16"""
from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import update
from sqlalchemy.orm import Session
from app.api.auth import check_request_origin
from app.api.dependencies import get_db, require_metrics_admin, require_roles
from app.models import AuditLog, SystemSettings, User
from app.services.system_metrics import SystemMetrics, collect_system_metrics

router = APIRouter(prefix='/api/admin/system-settings', tags=['Administración - Configuración'])


class SystemRead(BaseModel):
    """Valores de la configuración global que devuelve la API.

    Campos: current_academic_year, initial_karma, ranking_mode."""
    model_config = ConfigDict(from_attributes=True)
    current_academic_year: str
    initial_karma: int
    ranking_mode: Literal['NOMINAL', 'PSEUDONYMIZED', 'DISABLED']


class SystemChanges(BaseModel):
    """Cambios parciales de configuración y estado previo que debe seguir vigente al guardar.

    Campos: expected, initial_karma, ranking_mode."""
    model_config = ConfigDict(extra='forbid')
    expected: SystemRead
    initial_karma: int | None = Field(default=None, ge=0, strict=True)
    ranking_mode: Literal['NOMINAL', 'PSEUDONYMIZED', 'DISABLED'] | None = None

    @model_validator(mode='after')
    def validate_update(self):
        """Valida los cambios de configuración enviados junto al estado esperado."""
        if not (self.model_fields_set - {'expected'}):
            raise ValueError('Indica al menos un cambio.')
        if any(getattr(self, key) is None for key in self.model_fields_set):
            raise ValueError('No se admiten valores nulos.')
        return self


def current(db: Session) -> SystemSettings:
    """Obtiene el registro único de configuración global.

    Devuelve SystemSettings."""
    settings = db.get(SystemSettings, 1)
    if settings is None:
        raise HTTPException(503, 'Falta la configuración global. Ejecuta la inicialización del sistema.')
    return settings


@router.get('', summary="Consultar la configuración del sistema", response_model=SystemRead)
def read_system(db: Session = Depends(get_db),
                admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Consultar la configuración del sistema."""
    return current(db)


@router.patch('', summary="Modificar la configuración del sistema", response_model=SystemRead,
              dependencies=[Depends(check_request_origin)])
def patch_system(data: SystemChanges, db: Session = Depends(get_db),
                 admin: User = Depends(require_roles('ADMINISTRATOR'))):
    """Modificar la configuración del sistema.

    Entrada: data.
    Confirma la transacción en esta operación."""
    settings = current(db)
    before = SystemRead.model_validate(settings).model_dump()
    expected = data.expected.model_dump()
    changes = data.model_dump(exclude_unset=True, exclude={'expected'})
    if before != expected:
        raise HTTPException(409, 'La configuración ha cambiado. Actualiza la página antes de guardar.')
    if all(before[key] == value for key, value in changes.items()):
        raise HTTPException(422, 'No hay cambios.')

    # UPDATE atómico: los valores esperados se comprueban en el momento de
    # escribir para evitar que dos administradores se sobrescriban los cambios.
    statement = (
        update(SystemSettings)
        .where(
            SystemSettings.id == 1,
            SystemSettings.current_academic_year == expected['current_academic_year'],
            SystemSettings.initial_karma == expected['initial_karma'],
            SystemSettings.ranking_mode == expected['ranking_mode'],
        )
        .values(**changes)
    )
    result = db.execute(statement)
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(409, 'La configuración ha cambiado. Actualiza la página antes de guardar.')
    after = {**expected, **changes}
    db.add(AuditLog(
        user_id=admin.id, action='UPDATE', entity_type='SystemSettings', entity_id=1,
        created_at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
        old_values=expected, new_values=after,
    ))
    db.commit()
    db.refresh(settings)
    return settings


@router.get(
    "/metrics",
    summary="Consultar métricas del entorno del servidor",
    response_model=SystemMetrics,
    dependencies=[Depends(require_metrics_admin)],
)
def read_system_metrics(response: Response) -> SystemMetrics:
    """Entrega métricas agregadas sin renovar la sesión por el sondeo."""
    response.headers["Cache-Control"] = "no-store"
    return collect_system_metrics()
