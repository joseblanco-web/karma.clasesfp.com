"""Prueba el reparto de posiciones con empates parciales o totales, puntuaciones distintas y una lista vacía."""
from app.api.group_ranking import competition_positions


def test_posicions_compartides():
    assert competition_positions([50, 40, 40, 25]) == [1, 2, 2, 4]


def test_tots_empatats():
    assert competition_positions([10, 10, 10]) == [1, 1, 1]


def test_sense_empats():
    assert competition_positions([10, 5, -5]) == [1, 2, 3]


def test_llista_buida():
    assert competition_positions([]) == []
