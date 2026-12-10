"""Contratos Pydantic. Cuenta de acceso, rol, estado y operaciones de administración.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU14, RF03, BR01, RNF04"""


from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
)
from pydantic import model_validator

UserRole = Literal[
    "ADMINISTRATOR",
    "TEACHER",
    "STUDENT",
]


class UserRead(BaseModel):
    """Datos públicos de una cuenta de usuario."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    must_change_password: bool
    first_name: str | None
    last_name: str | None


class AdminBootstrap(BaseModel):
    """Datos para crear el primer administrador."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(max_length=254)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=150)
    password: SecretStr = Field(
        min_length=12,
        max_length=128,
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        """Normaliza el correo de entrada antes de validar el modelo."""
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator(
        "first_name",
        "last_name",
        mode="before",
    )
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        if isinstance(value, str):
            return value.strip()
        return value


class UserCreate(BaseModel):
    """Datos para crear una cuenta desde administración."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(max_length=254)
    role: Literal["TEACHER", "STUDENT"]

    first_name: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=150
    )

    password: SecretStr = Field(
        min_length=12, max_length=128
    )
    confirm_password: SecretStr = Field(
        min_length=12, max_length=128
    )

    @field_validator("email", mode="before")
    @classmethod
    def strip_email(cls, value):
        """Elimina espacios exteriores del correo antes de comprobar su formato."""
        return value.strip() if isinstance(value, str) else value

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value):
        """Convierte la dirección validada a minúsculas."""
        return str(value).lower()

    @field_validator(
        "first_name", "last_name", mode="before"
    )
    @classmethod
    def normalize_name(cls, value):
        """Normaliza el nombre recibido antes de validar sus restricciones."""
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_data(self):
        """Valida conjuntamente los campos de creación de cuenta antes de enviarlos al servicio."""
        if self.role == "TEACHER":
            if not self.first_name or not self.last_name:
                raise ValueError(
                    "El profesor debe tener nombre y apellidos"
                )

        if (
            self.password.get_secret_value()
            != self.confirm_password.get_secret_value()
        ):
            raise ValueError(
                "Las contraseñas no coinciden"
            )

        return self


class UserEditSnapshot(BaseModel):
    """Estado de la cuenta cuando se abrió el formulario."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    first_name: str | None
    last_name: str | None
    role: UserRole
    is_active: bool


class UserChanges(BaseModel):
    """Campos que el administrador puede modificar."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr | None = None
    first_name: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=150
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        """Normaliza el correo de entrada antes de validar el modelo."""
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator(
        "first_name", "last_name", mode="before"
    )
    @classmethod
    def normalize_names(cls, value):
        """Elimina los espacios exteriores de los campos de nombre y apellidos."""
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_changes(self):
        """Comprueba que la petición incluya cambios admitidos antes de aplicar la actualización."""
        if not self.model_fields_set:
            raise ValueError(
                "Debe indicarse al menos un campo"
            )

        if "email" in self.model_fields_set and self.email is None:
            raise ValueError(
                "El correo electrónico no puede ser nulo"
            )

        return self


class UserUpdateRequest(BaseModel):
    """Cambios solicitados en la cuenta y estado previo conocido por el administrador.

    Campos: expected, changes."""
    model_config = ConfigDict(extra="forbid")

    expected: UserEditSnapshot
    changes: UserChanges


class UserStatusRequest(BaseModel):
    """Estado de activación que se espera encontrar al modificar la cuenta.

    Campos: expected_is_active."""
    model_config = ConfigDict(extra="forbid")

    expected_is_active: bool
