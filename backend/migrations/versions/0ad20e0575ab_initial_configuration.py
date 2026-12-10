"""Datos iniciales de configuración y nivel universal.

Configuración inicial.

ID de revisión: 0ad20e0575ab
Revisa: 2e82fc9e090f

Inicializa la configuración global y el nivel universal de Karma FPGB.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.6, 2.7 | Anexo III | CU19, CU20, RF12, RF34, BR12"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0ad20e0575ab"
down_revision: Union[str, Sequence[str], None] = "2e82fc9e090f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INITIAL_YEAR = "2026-2027"
INITIAL_KARMA = 100
INITIAL_RANKING_MODE = "NOMINAL"
INITIAL_LEVEL_NAME = "Inicial"
INITIAL_LEVEL_INDICATOR = "⭐"


def upgrade() -> None:
    """Inserta los datos iniciales sin sobrescribir configuraciones existentes."""
    connection = op.get_bind()

    settings = connection.execute(
        sa.text(
            "SELECT current_academic_year, initial_karma, ranking_mode "
            "FROM system_settings WHERE id = 1"
        )
    ).mappings().first()

    if settings is None:
        connection.execute(
            sa.text(
                "INSERT INTO system_settings "
                "(id, current_academic_year, initial_karma, ranking_mode) "
                "VALUES (1, :year, :karma, :ranking)"
            ),
            {
                "year": INITIAL_YEAR,
                "karma": INITIAL_KARMA,
                "ranking": INITIAL_RANKING_MODE,
            },
        )
    elif (
        settings["current_academic_year"] != INITIAL_YEAR
        or settings["initial_karma"] != INITIAL_KARMA
        or settings["ranking_mode"] != INITIAL_RANKING_MODE
    ):
        raise RuntimeError(
            "SystemSettings ya existe con valores distintos; "
            "no se sobrescriben datos de configuración."
        )

    level = connection.execute(
        sa.text(
            "SELECT min_points, max_points, visual_indicator "
            "FROM karma_level WHERE name = :name"
        ),
        {"name": INITIAL_LEVEL_NAME},
    ).mappings().first()

    if level is None:
        connection.execute(
            sa.text(
                "INSERT INTO karma_level "
                "(name, description, min_points, max_points, "
                "visual_indicator, privileges) "
                "VALUES (:name, NULL, NULL, NULL, :indicator, NULL)"
            ),
            {"name": INITIAL_LEVEL_NAME, "indicator": INITIAL_LEVEL_INDICATOR},
        )
    elif (
        level["min_points"] is not None
        or level["max_points"] is not None
        or level["visual_indicator"] != INITIAL_LEVEL_INDICATOR
    ):
        raise RuntimeError(
            "El nivel 'Inicial' ya existe con valores distintos; "
            "no se sobrescriben niveles configurados."
        )


def downgrade() -> None:
    """Evita borrar los registros protegidos por las reglas del dominio."""
    raise RuntimeError(
        "Esta migración de datos no se revierte automáticamente: "
        "SystemSettings y KarmaLevel prohíben el borrado físico. "
        "Para recuperar un estado anterior, restaure una copia de seguridad."
    )
