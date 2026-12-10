"""Contratos Pydantic. Matrícula de un estudiante en un grupo, alias, estado y saldo inicial asignado.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | Anexo IV | CU16, RF04, RF31, RF39, RF40, RF41, BR03, BR04, BR05, BR15, BR20"""


from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class EnrollmentCreate(BaseModel):
    """Datos para matricular un estudiante."""

    model_config = ConfigDict(extra="forbid")

    student_id: int = Field(gt=0)
    group_id: int = Field(gt=0)

    alias: str | None = Field(
        default=None,
        min_length=3,
        max_length=20,
        pattern=r"^[A-Za-z0-9]{3,20}$",
    )

    @field_validator("alias", mode="before")
    @classmethod
    def normalize_alias(cls, value):
        """Normaliza el alias antes de validar el formato admitido."""
        if isinstance(value, str):
            return value.strip()
        return value


class EnrollmentRead(BaseModel):
    """Datos de una matrícula."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    group_id: int
    alias: str
    initial_karma: int
    is_active: bool


class EnrollmentAliasChanges(BaseModel):
    """Modificación permitida sobre una matrícula."""

    model_config = ConfigDict(extra="forbid")

    alias: str = Field(
        min_length=3,
        max_length=20,
        pattern=r"^[A-Za-z0-9]{3,20}$",
    )

    @field_validator("alias", mode="before")
    @classmethod
    def normalize_alias(cls, value):
        """Normaliza el alias antes de validar el formato admitido."""
        if isinstance(value, str):
            return value.strip()
        return value


class EnrollmentUpdateRequest(BaseModel):
    """Modifica el alias con control de concurrencia."""

    model_config = ConfigDict(extra="forbid")

    expected: EnrollmentRead
    changes: EnrollmentAliasChanges


class EnrollmentStatusRequest(BaseModel):
    """Solicita un cambio de estado."""

    model_config = ConfigDict(extra="forbid")

    expected: EnrollmentRead
