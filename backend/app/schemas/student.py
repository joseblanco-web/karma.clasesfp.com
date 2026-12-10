"""Contratos Pydantic. Ficha académica del estudiante y vínculo opcional con una cuenta de acceso.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU16, RF04, BR03"""


from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)
from pydantic import model_validator


class StudentCreate(BaseModel):
    """Datos necesarios para registrar un estudiante."""

    model_config = ConfigDict(extra="forbid")

    first_name: str = Field(
        min_length=1,
        max_length=100,
    )

    last_name: str = Field(
        min_length=1,
        max_length=150,
    )

    nia: str | None = Field(
        default=None,
        min_length=1,
        max_length=30,
    )

    user_id: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator(
        "first_name",
        "last_name",
        "nia",
        mode="before",
    )
    @classmethod
    def normalize_text(cls, value):
        """Normaliza los campos de texto antes de aplicar las restricciones del esquema."""
        if isinstance(value, str):
            return value.strip()
        return value


class StudentRead(BaseModel):
    """Datos del estudiante devueltos por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    nia: str | None
    user_id: int | None


class StudentChanges(BaseModel):
    """Campos académicos modificables."""

    model_config = ConfigDict(extra="forbid")

    first_name: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=150
    )
    nia: str | None = Field(
        default=None, min_length=1, max_length=30
    )

    @field_validator(
        "first_name", "last_name", "nia",
        mode="before",
    )
    @classmethod
    def normalize_text(cls, value):
        """Normaliza los campos de texto antes de aplicar las restricciones del esquema."""
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_changes(self):
        """Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización."""
        if not self.model_fields_set:
            raise ValueError(
                "Debe indicarse al menos un campo"
            )

        for field in ("first_name", "last_name"):
            if (
                field in self.model_fields_set
                and getattr(self, field) is None
            ):
                raise ValueError(
                    f"El campo {field} no puede ser nulo"
                )

        return self


class StudentUpdateRequest(BaseModel):
    """Datos de la modificación y estado previo de la ficha académica.

    Campos: expected, changes."""
    model_config = ConfigDict(extra="forbid")

    expected: StudentRead
    changes: StudentChanges


class StudentLinkAccountRequest(BaseModel):
    """Cuenta que se vinculará al estudiante y estado esperado de la ficha.

    Campos: expected, user_id."""
    model_config = ConfigDict(extra="forbid")

    expected: StudentRead
    user_id: int = Field(gt=0)


class StudentUnlinkAccountRequest(BaseModel):
    """Estado esperado de la ficha antes de desvincular su cuenta.

    Campos: expected."""
    model_config = ConfigDict(extra="forbid")

    expected: StudentRead
