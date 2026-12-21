"""Contratos Pydantic. Identidad del grupo, curso académico y estado operativo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU15, RF04, BR02"""


from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class GroupCreate(BaseModel):
    """Datos necesarios para crear un grupo."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        min_length=1,
        max_length=100,
    )

    academic_year: str = Field(
        pattern=r"^[0-9]{4}-[0-9]{4}$",
    )

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        if isinstance(value, str):
            return value.strip().upper()
        return value

    @model_validator(mode="after")
    def validate_academic_year(self):
        """Comprueba el formato de curso académico que acepta el esquema."""
        start, end = map(
            int,
            self.academic_year.split("-"),
        )

        if end != start + 1:
            raise ValueError(
                "El curso académico debe contener "
                "dos años consecutivos"
            )

        return self


class GroupUpdate(BaseModel):
    """Cambia el nombre del grupo y conserva el curso y sus relaciones."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        return value.strip().upper() if isinstance(value, str) else value



class GroupRead(BaseModel):
    """Datos públicos de un grupo académico."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    academic_year: str
    is_active: bool


class GroupListItem(GroupRead):
    """Grupo y disponibilidad del borrado físico en el listado administrativo."""

    can_delete: bool
