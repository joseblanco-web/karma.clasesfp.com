"""Configuración de Alembic para generar SQL o aplicar revisiones mediante una conexión.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF01, RNF12"""


from logging.config import fileConfig

from alembic import context

from app.db.base import Base
from app.db.session import engine

# Importamos los modelos para registrarlos en Base.metadata.
import app.models  # noqa: F401


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    """Genera migraciones SQL sin conexión activa."""

    context.configure(
        url=engine.url.render_as_string(
            hide_password=False
        ),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Ejecuta migraciones sobre SQLite."""

    with engine.begin() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
