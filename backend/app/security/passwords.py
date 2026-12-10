"""Generación y verificación de hashes Argon2id.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8 | CU01, CU03, RNF03"""


from argon2 import PasswordHasher
from argon2.low_level import Type
from argon2.exceptions import (
    VerificationError,
    InvalidHashError,
)


password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)


def hash_password(password: str) -> str:
    """Genera un hash Argon2id de la contraseña."""
    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str,
) -> bool:
    """Comprueba una contraseña frente a su hash."""
    try:
        return password_hasher.verify(
            password_hash,
            password,
        )
    except (VerificationError, InvalidHashError):
        return False
