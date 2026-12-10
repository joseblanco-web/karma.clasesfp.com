"""Intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

Cálculo centralizado y validación de la cobertura completa de los niveles de Karma.

Los intervalos incluyen sus extremos. NULL equivale a infinito negativo o positivo.
Si la configuración está incompleta, no se asigna ningún nivel.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.7, 2.8 | CU19, RF12, RF13, RF14, BR12, BR13, BR14"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol, TypeVar


class HasLevelRange(Protocol):
    """Interfaz de lectura de los límites inferior y superior de un nivel.

    Campos: min_points, max_points."""
    min_points: int | None
    max_points: int | None


T = TypeVar("T", bound=HasLevelRange)


class KarmaLevelConfigurationError(ValueError):
    """Los intervalos de niveles no cubren todos los enteros exactamente una vez."""


def validate_level_coverage(levels: Iterable[T]) -> list[T]:
    """Devuelve los niveles ordenados o rechaza huecos, solapamientos y extremos cerrados."""
    ordered = sorted(
        levels,
        key=lambda level: (
            level.min_points is not None,
            level.min_points if level.min_points is not None else 0,
        ),
    )
    if not ordered:
        raise KarmaLevelConfigurationError("Define al menos un nivel de karma.")
    if ordered[0].min_points is not None:
        raise KarmaLevelConfigurationError("El primer nivel debe tener el mínimo abierto (NULL).")
    if ordered[-1].max_points is not None:
        raise KarmaLevelConfigurationError("El último nivel debe tener el máximo abierto (NULL).")

    for i, level in enumerate(ordered):
        lower, upper = level.min_points, level.max_points
        if lower is not None and upper is not None and lower > upper:
            raise KarmaLevelConfigurationError("El mínimo de un nivel supera el máximo.")
        if i == len(ordered) - 1:
            continue
        # BR12. Con límites inclusivos, el mínimo siguiente debe ser el máximo anterior más uno.
        following = ordered[i + 1]
        if upper is None or following.min_points is None:
            raise KarmaLevelConfigurationError("Hay niveles con intervalos solapados.")
        if following.min_points != upper + 1:
            raise KarmaLevelConfigurationError(
                "Los intervalos de karma deben ser consecutivos, sin huecos ni solapamientos."
            )
    return ordered


def find_karma_level(points: int, levels: Iterable[T]) -> T:
    """Identifica un único nivel vigente para cualquier saldo entero."""
    ordered = validate_level_coverage(levels)
    for level in ordered:
        if (level.min_points is None or points >= level.min_points) and (
            level.max_points is None or points <= level.max_points
        ):
            return level
    # Comprobación adicional frente a configuraciones contradictorias.
    raise KarmaLevelConfigurationError("La puntuación no corresponde a ningún nivel.")


def find_next_karma_level(points: int, levels: Iterable[T]) -> T | None:
    """Devuelve el nivel siguiente al saldo actual, si lo hay."""
    ordered = validate_level_coverage(levels)
    for level in ordered:
        if level.min_points is not None and level.min_points > points:
            return level
    return None
