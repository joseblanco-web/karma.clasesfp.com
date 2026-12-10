"""Pruebas de consultas administrativas de movimientos, saldos y eventos de auditoría.

CU21: auditoría de anulaciones con paginación en el servidor y permisos HTTP.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU21, RF20, RF45, RNF06, BR11"""
from tests.test_karma_end_to_end import environment, movement_payload


def test_admin_cancellation_query_excludes_valid_movements_and_paginates(environment):
    """La consulta administrativa pagina únicamente movimientos anulados."""
    e = environment
    ids = []
    for behavior_id in (e.ids.positive, e.ids.negative, e.ids.positive):
        response = e.client.post(
            "/api/teacher/karma-transactions",
            json=movement_payload(e.ids, behavior_id),
            headers={"X-Karma-Request": "1"},
        )
        assert response.status_code == 201, response.text
        ids.append(response.json()["id"])

    for transaction_id in ids[:2]:
        response = e.client.post(
            f"/api/teacher/karma-transactions/{transaction_id}/cancel",
            json={"reason": "Anotació de prova introduïda per error"},
            headers={"X-Karma-Request": "1"},
        )
        assert response.status_code == 200, response.text

    e.login_as(e.ids.admin, "ADMINISTRATOR")
    query = "/api/admin/karma-transactions?is_cancelled=true&limit=1"

    first = e.client.get(query + "&offset=0")
    second = e.client.get(query + "&offset=1")
    beyond = e.client.get(query + "&offset=2")
    for response in (first, second, beyond):
        assert response.status_code == 200, response.text
        assert response.json()["total"] == 2

    assert len(first.json()["items"]) == 1
    assert len(second.json()["items"]) == 1
    assert beyond.json()["items"] == []
    returned = first.json()["items"] + second.json()["items"]
    assert {item["id"] for item in returned} == set(ids[:2])
    assert all(item["is_cancelled"] for item in returned)
    assert all(item["cancelled_by_user_id"] == e.ids.teacher for item in returned)
    assert all(item["cancelled_at"] for item in returned)
    assert all(item["cancellation_reason"] == "Anotació de prova introduïda per error" for item in returned)
    assert ids[2] not in [item["id"] for item in returned]


def test_cancellation_query_rejects_non_admin_roles(environment):
    """La consulta de anulaciones exige el rol administrativo."""
    e = environment
    for role, user_id in (("TEACHER", e.ids.teacher), ("STUDENT", e.ids.teacher)):
        e.login_as(user_id, role)
        response = e.client.get("/api/admin/karma-transactions?is_cancelled=true")
        assert response.status_code == 403

    # Una cuenta con cambio de contraseña obligatorio no puede consultar la auditoría.
    from types import SimpleNamespace
    from app.api.dependencies import get_authenticated_user
    from app.main import app
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(
        id=e.ids.admin, role="ADMINISTRATOR", is_active=True,
        must_change_password=True,
    )
    response = e.client.get("/api/admin/karma-transactions?is_cancelled=true")
    assert response.status_code == 403
