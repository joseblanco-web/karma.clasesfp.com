"""Contratos Pydantic. Registro y anulación de movimientos con autoría, fechas y puntuación histórica.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU05, CU06, RF07, RF08, RF09, RF18, RF19, RF20, BR09, BR10, BR11"""

from datetime import datetime, timezone


from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    UUID4,
    field_validator,
)


class KarmaTransactionCreate(BaseModel):
    """Datos necesarios para registrar Karma."""

    model_config = ConfigDict(extra="forbid")

    enrollment_id: int = Field(gt=0)
    behavior_id: int = Field(gt=0)

    observation: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )

    occurred_at: datetime | None = None

    idempotency_key: UUID4

    @field_validator("occurred_at")
    @classmethod
    def validate_occurrence_timezone(cls, value):
        """Exige una fecha con zona horaria y la convierte a UTC para comparar instantes."""
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("La fecha de la conducta debe incluir la zona horaria.")
        return value.astimezone(timezone.utc) if value is not None else None

    @field_validator("observation", mode="before")
    @classmethod
    def normalize_observation(cls, value):
        """Elimina espacios exteriores de la observación antes de validar el campo."""
        if isinstance(value, str):
            return value.strip()
        return value


class KarmaTransactionRead(BaseModel):
    """Datos de un movimiento de Karma."""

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

    idempotency_key: str


class KarmaTransactionCancelRequest(BaseModel):
    """Solicitud de anulación de un movimiento."""

    model_config = ConfigDict(extra="forbid")

    reason: str = Field(
        min_length=10,
        max_length=500,
    )

    @field_validator("reason", mode="before")
    @classmethod
    def normalize_reason(cls, value):
        """Elimina espacios exteriores del motivo de anulación antes de validar el campo."""
        if isinstance(value, str):
            return value.strip()
        return value
