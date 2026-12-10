"""Contratos Pydantic. Saldo, nivel e historial de la matrícula dentro del ámbito docente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13"""


from pydantic import BaseModel, ConfigDict


class KarmaSummaryRead(BaseModel):
    """Resumen del Karma de una matrícula."""

    enrollment_id: int
    group_id: int
    alias: str

    initial_karma: int
    net_points: int
    current_karma: int

    valid_movements: int
    cancelled_movements: int

    level_name: str | None = None
    level_indicator: str | None = None
    level_privileges: str | None = None


class KarmaMovementRead(BaseModel):
    """Movimiento mostrado en el historial."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enrollment_id: int
    behavior_id: int
    registered_by_user_id: int

    behavior_name_applied: str
    points_applied: int

    occurred_at: str
    created_at: str
    observation: str | None

    is_cancelled: bool
    cancelled_by_user_id: int | None
    cancelled_at: str | None
    cancellation_reason: str | None


class KarmaHistoryPage(BaseModel):
    """Página de movimientos de una matrícula."""

    enrollment_id: int
    total: int
    offset: int
    limit: int

    items: list[KarmaMovementRead]
