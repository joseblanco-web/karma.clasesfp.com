"""Pruebas de consulta docente del catálogo activo para seleccionar la conducta de un movimiento.

Contrato del catálogo docente: SQLite temporal; no toca la BD de trabajo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU05, RF07, RF05, BR09"""

import pytest

from app.models import KarmaBehavior
from tests.test_karma_end_to_end import environment


URL = "/api/teacher/behaviors"


def test_teacher_sees_only_active_positive_and_negative_behaviors(environment):
    """El docente ve las conductas activas de ambos signos."""
    e = environment
    response = e.client.get(URL)
    assert response.status_code == 200, response.text
    data = response.json()
    assert {item["id"] for item in data} == {e.ids.positive, e.ids.negative}
    assert {item["type"] for item in data} == {"POSITIVE", "NEGATIVE"}
    assert all(set(item) == {"id", "name", "type", "points"} for item in data)


def test_teacher_does_not_see_deactivated_behaviors(environment):
    """Una conducta desactivada queda fuera del catálogo docente."""
    e = environment
    with e.session() as db:
        behavior = db.get(KarmaBehavior, e.ids.negative)
        behavior.is_active = False
        db.commit()
    response = e.client.get(URL)
    assert response.status_code == 200, response.text
    assert [item["id"] for item in response.json()] == [e.ids.positive]


@pytest.mark.parametrize("role", ["ADMINISTRATOR", "STUDENT"])
def test_only_teacher_can_read_teacher_catalog(environment, role):
    """La consulta del catálogo docente comprueba el rol."""
    e = environment
    e.login_as(e.ids.admin if role == "ADMINISTRATOR" else 999, role)
    response = e.client.get(URL)
    assert response.status_code == 403, response.text


def test_teacher_catalog_is_listed_in_openapi():
    """El catálogo docente está publicado en OpenAPI."""
    from app.main import app

    contract = app.openapi()
    route = contract["paths"][URL]["get"]
    assert route["responses"]["200"]["content"]["application/json"]["schema"]["type"] == "array"
    assert "TeacherBehaviorRead" in contract["components"]["schemas"]
