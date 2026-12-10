"""Elección de un alias disponible dentro del grupo al matricular al estudiante.

Catálogo inicial de alias de animales para matrículas (RF40).

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | Anexo IV | CU16, RF40, BR15"""
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Enrollment

ANIMAL_ALIASES = (
    "AguilaReial", "LlopIberic", "GuineuArtica", "LleoValent",
    "TigreDeBengala", "PanteraNegra", "OsBru", "DofiMular",
    "TauroBlau", "FalcoPelegri", "FlamencRosa",
    "CamaleoVerd", "CavallAlat", "CangurRoig", "EricoBlau",
    "PandaGegant", "CoalaDaurat", "TeixoCoratjos",
)


def next_animal_alias(db: Session, group_id: int) -> str:
    """Genera un alias único por grupo, incluso si los 18 nombres ya están ocupados."""
    used = {
        value.casefold()
        for value in db.scalars(
            select(Enrollment.alias).where(Enrollment.group_id == group_id)
        ).all()
    }
    for candidate in ANIMAL_ALIASES:
        if candidate.casefold() not in used:
            return candidate
    number = 2
    while True:
        for base in ANIMAL_ALIASES:
            suffix = str(number)
            candidate = base[:20 - len(suffix)] + suffix
            if candidate.casefold() not in used:
                return candidate
        number += 1
