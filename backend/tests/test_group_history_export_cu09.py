"""Pruebas de exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas.

CU09: integridad del CSV, anulaciones y autorización de acceso al grupo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU09, RF10, RF44, BR06, RNF05"""
import csv
from io import StringIO

import pytest

from tests.test_group_summary_cu08 import populated_group
from app.services import group_history_export_service as service
from app.services.teacher_group_service import TeacherGroupNotAvailableError
from app.services import teacher_group_service


@pytest.fixture
def configured_group(populated_group, monkeypatch):
    """Prepara el escenario de exportación CSV por grupo y periodo, con estado de anulación y fechas diferenciadas."""
    monkeypatch.setattr(service, 'SessionLocal', teacher_group_service.SessionLocal)
    return populated_group


def test_csv_contains_group_history_and_cancelled_movements(configured_group):
    """El CSV incluye el historial del grupo y sus movimientos anulados."""
    teacher_id, _, group_id, _, _ = configured_group
    result = service.export_group_history(group_id, teacher_id)
    items = list(csv.DictReader(StringIO(result)))
    assert len(items) == 5
    assert sum(row["Anulado"] == "Sí" for row in items) == 1
    assert sum(row["Anulado"] == "No" for row in items) == 4
    assert {row["Alias"] for row in items} == {"AguilaReial", "LlopIberic", "GuineuArtica"}
    assert all(row["ID del movimiento"].isdigit() for row in items)


def test_foreign_group_export_forbidden(configured_group):
    """Se rechaza la exportación de grupos ajenos."""
    teacher_id, other_teacher_id, group_id, _, foreign_group_id = configured_group
    with pytest.raises(TeacherGroupNotAvailableError):
        service.export_group_history(foreign_group_id, teacher_id)
    with pytest.raises(TeacherGroupNotAvailableError):
        service.export_group_history(group_id, other_teacher_id)


@pytest.mark.parametrize("dangerous", ["=1+1", " +SUM(A1)", "-5+4", "@HYPERLINK", "\t=1"])
def test_csv_formula_sanitization(dangerous):
    """Las celdas que podrían interpretarse como fórmulas se neutralizan."""
    assert service.safe_csv(dangerous).startswith("'")


def test_csv_dates_distinguish_occurrence_and_registration(configured_group):
    """El CSV distingue la fecha de la conducta de la fecha de registro."""
    teacher_id, _, group_id, _, _ = configured_group
    items = list(csv.DictReader(StringIO(service.export_group_history(group_id, teacher_id))))
    assert items
    assert all("Fecha de la conducta" in item and "Fecha del registro" in item for item in items)
    assert all(item["Fecha de la conducta"] and item["Fecha del registro"] for item in items)


def test_csv_filters_on_occurrence_date_and_includes_cancelled(configured_group):
    """El filtro utiliza la fecha de la conducta e incluye anulaciones."""
    from datetime import date
    teacher_id, _, group_id, _, _ = configured_group
    result = service.export_group_history(
        group_id, teacher_id,
        start_date=date(2026, 10, 23),
        end_date=date(2026, 10, 23),
    )
    items = list(csv.DictReader(StringIO(result)))
    assert len(items) == 5
    assert sum(item["Anulado"] == "Sí" for item in items) == 1

    empty = service.export_group_history(
        group_id, teacher_id,
        start_date=date(2026, 9, 1),
        end_date=date(2026, 9, 30),
    )
    assert list(csv.DictReader(StringIO(empty))) == []
    assert "Fecha de la conducta" in empty
    assert "Fecha del registro" in empty


def test_csv_open_date_ranges(configured_group):
    """La consulta admite periodos abiertos por cualquiera de los extremos."""
    from datetime import date
    teacher_id, _, group_id, _, _ = configured_group
    before = service.export_group_history(group_id, teacher_id, end_date=date(2026, 10, 22))
    after = service.export_group_history(group_id, teacher_id, start_date=date(2026, 10, 24))
    assert list(csv.DictReader(StringIO(before))) == []
    assert list(csv.DictReader(StringIO(after))) == []
