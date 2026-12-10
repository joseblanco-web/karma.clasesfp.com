"""Creación de la cuenta administradora inicial del entorno.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RF03, BR01, RNF01"""


from datetime import datetime, timezone
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import SessionLocal
from app.models import User, AuditLog
from app.schemas.user import AdminBootstrap
from app.security.passwords import hash_password


def main() -> None:
    """Creación de la cuenta administradora inicial del entorno.

    Confirma la transacción en esta operación."""
    print("=== KARMA FPGB: ADMINISTRADOR INICIAL ===")

    # Solo se permite si no existe un administrador.
    with SessionLocal() as session:
        existing = session.scalar(
            select(User.id).where(
                User.role == "ADMINISTRATOR"
            )
        )

        if existing is not None:
            print("Ya existe una cuenta administradora.")
            return

    email = input("Correo electrónico: ")
    first_name = input("Nombre: ")
    last_name = input("Apellidos: ")

    password = getpass("Contraseña: ")
    confirmation = getpass("Repetir contraseña: ")

    if password != confirmation:
        print("Las contraseñas no coinciden.")
        return

    try:
        data = AdminBootstrap(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
        )

    except ValidationError as exc:
        print("Los datos no son válidos:")

        for error in exc.errors(include_input=False):
            field = ".".join(map(str, error["loc"]))
            print(f"  {field}: {error['msg']}")

        return

    try:
        with SessionLocal() as session:
            # Reserva la escritura antes de comprobar
            # nuevamente si existe un administrador.
            session.connection().exec_driver_sql(
                "BEGIN IMMEDIATE"
            )

            existing = session.scalar(
                select(User.id).where(
                    User.role == "ADMINISTRATOR"
                )
            )

            if existing is not None:
                print("Ya existe un administrador.")
                return

            existing_email = session.scalar(
                select(User.id).where(
                    User.email == str(data.email)
                )
            )

            if existing_email is not None:
                print("El correo ya está registrado.")
                return

            user = User(
                email=str(data.email),
                first_name=data.first_name,
                last_name=data.last_name,
                password_hash=hash_password(
                    data.password.get_secret_value()
                ),
                role="ADMINISTRATOR",
                is_active=True,
                must_change_password=True,
                session_version=1,
            )

            session.add(user)
            session.flush()

            # Evento técnico de instalación.
            # No atribuimos la operación a una sesión
            # de usuario que todavía no existe.
            audit = AuditLog(
                user_id=None,
                action="MIGRATION",
                entity_type="SYSTEM",
                entity_id=None,
                created_at=datetime.now(
                    timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                old_values=None,
                new_values={
                    "operation": "bootstrap_admin",
                    "created_user_id": user.id,
                    "role": "ADMINISTRATOR",
                },
            )

            session.add(audit)
            session.commit()

            print("\nAdministrador creado correctamente.")
            print(f"ID: {user.id}")
            print(f"Correo: {user.email}")
            print("Cambio de contraseña obligatorio: Sí")

    except SQLAlchemyError as exc:
        print(
            "No se ha creado el administrador. "
            f"Error de base de datos: {type(exc).__name__}"
        )
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
