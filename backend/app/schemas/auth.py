"""Contratos Pydantic. Inicio y cierre de sesión y cambio de contraseña de la cuenta autenticada.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU02, CU03, RF01, RF02, RF35, RF36, RF38, BR21"""


from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
)
from pydantic import model_validator

class LoginRequest(BaseModel):
    """Datos necesarios para iniciar sesión."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: SecretStr = Field(
        min_length=1,
        max_length=1024,
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        """Normaliza el correo de entrada antes de validar el modelo."""
        if isinstance(value, str):
            return value.strip().lower()
        return value


class ChangePasswordRequest(BaseModel):
    """Datos necesarios para cambiar la contraseña."""

    model_config = ConfigDict(extra="forbid")

    current_password: SecretStr = Field(
        min_length=1,
        max_length=1024,
    )

    new_password: SecretStr = Field(
        min_length=12,
        max_length=128,
    )

    confirm_password: SecretStr = Field(
        min_length=12,
        max_length=128,
    )

    @model_validator(mode="after")
    def validate_passwords(self):
        """Comprueba que la nueva contraseña y su confirmación coincidan."""
        new = self.new_password.get_secret_value()
        confirm = self.confirm_password.get_secret_value()

        if new != confirm:
            raise ValueError(
                "Las contraseñas nuevas no coinciden"
            )

        return self
