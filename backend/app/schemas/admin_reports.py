"""Contratos Pydantic. Consultas administrativas de movimientos, saldos y eventos de auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU21, RF20, RF45, RNF06, BR11"""


from typing import Any

from pydantic import BaseModel, ConfigDict

from app.schemas.karma_query import (
    KarmaMovementRead,
)


class AdminKarmaPage(BaseModel):
    """Listado paginado de movimientos de Karma."""

    total: int
    offset: int
    limit: int

    items: list[KarmaMovementRead]


class AuditLogRead(BaseModel):
    """Registro de auditoría para el administrador."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    action: str
    entity_type: str
    entity_id: int | None
    created_at: str

    old_values: dict[str, Any] | None
    new_values: dict[str, Any] | None


class AuditLogPage(BaseModel):
    """Listado paginado de eventos de auditoría."""

    total: int
    offset: int
    limit: int

    items: list[AuditLogRead]
