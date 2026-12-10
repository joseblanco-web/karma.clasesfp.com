"""Contratos Pydantic. Catálogo de conductas, signo de la puntuación y estado de disponibilidad.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU18, RF05, RF06, RF22, BR09"""


from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


BehaviorType = Literal["POSITIVE", "NEGATIVE"]


class KarmaBehaviorCreate(BaseModel):
    """Datos necesarios para crear una conducta."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    type: BehaviorType

    points: int = Field(strict=True)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_points(self):

        """Comprueba que el signo de la puntuación sea compatible con el tipo de conducta."""
        if self.type == "POSITIVE" and self.points <= 0:
            raise ValueError(
                "Las conductas positivas deben sumar puntos"
            )

        if self.type == "NEGATIVE" and self.points >= 0:
            raise ValueError(
                "Las conductas negativas deben restar puntos"
            )

        return self


class KarmaBehaviorRead(BaseModel):
    """Datos de una conducta devueltos por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: BehaviorType
    points: int
    is_active: bool


class KarmaBehaviorChanges(BaseModel):
    """Campos modificables de una conducta."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )
    type: BehaviorType | None = None

    points: int | None = Field(
        default=None,
        strict=True,
    )

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_changes(self):
        """Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización."""
        if not self.model_fields_set:
            raise ValueError(
                "Debe indicarse al menos un campo"
            )

        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(
                    f"El campo {field} no puede ser nulo"
                )

        return self


class KarmaBehaviorUpdateRequest(BaseModel):
    """Edición con comprobación del estado original."""

    model_config = ConfigDict(extra="forbid")

    expected: KarmaBehaviorRead
    changes: KarmaBehaviorChanges


class KarmaBehaviorStatusRequest(BaseModel):
    """Activación o desactivación con control de concurrencia."""

    model_config = ConfigDict(extra="forbid")

    expected: KarmaBehaviorRead
