"""Contratos Pydantic. Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

Esquemas para la administración de niveles (paso 37.3).

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU19, RF12, RF13, RF14, BR12, BR13, BR14"""
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator


class LevelValues(BaseModel):
    """Nombre, privilegios, indicador y límites de puntos admitidos para el alta de un nivel.

    Campos: name, description, min_points, max_points, visual_indicator, privileges."""
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=1, max_length=500)
    min_points: int | None = Field(default=None, strict=True)
    max_points: int | None = Field(default=None, strict=True)
    visual_indicator: str = Field(min_length=1, max_length=50)
    privileges: str | None = Field(default=None, min_length=1, max_length=1000)

    @field_validator('name', 'description', 'visual_indicator', 'privileges', mode='before')
    @classmethod
    def trim(cls, value):
        """Elimina espacios al principio y al final de los valores de texto."""
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode='after')
    def validate_range(self):
        """Rechaza un intervalo cuyo mínimo sea mayor que su máximo."""
        if (self.min_points is not None and self.max_points is not None
                and self.min_points > self.max_points):
            raise ValueError('El mínimo no puede superar el máximo.')
        return self


class LevelRead(LevelValues):
    """Valores del nivel persistido junto con su identificador.

    Campos: id."""
    model_config = ConfigDict(from_attributes=True)
    id: int


class LevelChanges(BaseModel):
    """Campos del nivel que se pueden modificar en una actualización parcial.

    Campos: name, description, min_points, max_points, visual_indicator, privileges."""
    model_config = ConfigDict(extra='forbid')
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=1, max_length=500)
    min_points: int | None = Field(default=None, strict=True)
    max_points: int | None = Field(default=None, strict=True)
    visual_indicator: str | None = Field(default=None, min_length=1, max_length=50)
    privileges: str | None = Field(default=None, min_length=1, max_length=1000)

    @field_validator('name', 'description', 'visual_indicator', 'privileges', mode='before')
    @classmethod
    def trim(cls, value):
        """Elimina espacios al principio y al final de los valores de texto."""
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode='after')
    def nonempty(self):
        """Exige al menos un cambio y comprueba los campos que no admiten valores nulos."""
        if not self.model_fields_set:
            raise ValueError('Indica al menos un cambio.')
        if ('name' in self.model_fields_set and self.name is None) or (
            'visual_indicator' in self.model_fields_set and self.visual_indicator is None
        ):
            raise ValueError('El nombre y el indicador no pueden ser nulos.')
        return self


class LevelUpdate(BaseModel):
    """Cambios solicitados y estado previo utilizado para detectar modificaciones concurrentes.

    Campos: expected, changes."""
    model_config = ConfigDict(extra='forbid')
    expected: LevelRead
    changes: LevelChanges



class LevelInterval(BaseModel):
    """Identidad y límites exactos. NULL representa un extremo abierto."""
    model_config = ConfigDict(extra="forbid")
    id: int = Field(gt=0, strict=True)
    min_points: int | None = Field(strict=True)
    max_points: int | None = Field(strict=True)

    @model_validator(mode="after")
    def valid_interval(self):
        """Comprueba el orden de los extremos cuando ambos están definidos."""
        if (self.min_points is not None and self.max_points is not None
                and self.min_points > self.max_points):
            raise ValueError("El mínimo no puede superar el máximo.")
        return self


class LevelIntervalsUpdate(BaseModel):
    """Reasigna todos los límites en una sola transacción atómica."""
    model_config = ConfigDict(extra="forbid")
    expected: list[LevelInterval] = Field(min_length=1)
    changes: list[LevelInterval] = Field(min_length=1)
    additions: list[LevelValues] = Field(default_factory=list)
