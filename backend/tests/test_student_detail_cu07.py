"""Pruebas de saldo, nivel e historial de la matrícula dentro del ámbito docente.

CU07: la ficha docente distingue la fecha de la conducta de la fecha de registro.

Las pruebas usan la base SQLite temporal de la suite.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU07, RF10, RF11, RF13, RF15, BR06, BR08, BR13"""
from uuid import uuid4

from tests.test_karma_end_to_end import environment, movement_payload

WRITE_HEADERS = {"X-Karma-Request": "1"}


def test_retroactive_history_shows_both_timestamps_and_correct_balance(environment):
    """El historial retroactivo muestra ambas fechas y el saldo correcto."""
    e = environment
    payload = movement_payload(e.ids, e.ids.positive, key=str(uuid4()))
    payload["occurred_at"] = "2026-09-12T09:30:00+02:00"

    registered = e.client.post(
        "/api/teacher/karma-transactions", json=payload, headers=WRITE_HEADERS
    )
    assert registered.status_code == 201, registered.text

    detail = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    )
    assert detail.status_code == 200, detail.text
    assert detail.json()["current_karma"] == 106
    assert detail.json()["valid_movements"] == 1
    assert detail.json()["level_name"] is not None

    history = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions",
        params={"offset": 0, "limit": 10},
    )
    assert history.status_code == 200, history.text
    assert history.json()["total"] == 1
    item = history.json()["items"][0]
    assert item["occurred_at"] == "2026-09-12T07:30:00.000000Z"
    assert item["created_at"] == registered.json()["created_at"]
    assert item["created_at"] > item["occurred_at"]
    assert item["behavior_name_applied"] == registered.json()["behavior_name_applied"]

    cancelled = e.client.post(
        f"/api/teacher/karma-transactions/{item['id']}/cancel",
        json={"reason": "Anotació retroactiva duplicada en la prova"},
        headers=WRITE_HEADERS,
    )
    assert cancelled.status_code == 200, cancelled.text

    history_after = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions"
    )
    assert history_after.status_code == 200, history_after.text
    saved = history_after.json()["items"][0]
    assert saved["is_cancelled"] is True
    assert saved["occurred_at"] == item["occurred_at"]
    assert saved["created_at"] == item["created_at"]
    assert saved["cancelled_at"] is not None

    summary = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    )
    assert summary.json()["current_karma"] == 100
    assert summary.json()["cancelled_movements"] == 1


def test_student_detail_pagination_10_25_50_keeps_stable_total(environment):
    """El total permanece estable al cambiar el tamaño de página."""
    e = environment
    for _ in range(26):
        result = e.client.post(
            "/api/teacher/karma-transactions",
            json=movement_payload(e.ids, e.ids.positive, key=str(uuid4())),
            headers=WRITE_HEADERS,
        )
        assert result.status_code == 201, result.text

    url = f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions"
    first = e.client.get(url, params={"offset": 0, "limit": 10})
    second = e.client.get(url, params={"offset": 10, "limit": 10})
    larger = e.client.get(url, params={"offset": 0, "limit": 25})
    all_items = e.client.get(url, params={"offset": 0, "limit": 50})

    for response in (first, second, larger, all_items):
        assert response.status_code == 200, response.text
        assert response.json()["total"] == 26

    assert len(first.json()["items"]) == 10
    assert len(second.json()["items"]) == 10
    assert len(larger.json()["items"]) == 25
    assert len(all_items.json()["items"]) == 26
    assert not (
        {row["id"] for row in first.json()["items"]}
        & {row["id"] for row in second.json()["items"]}
    )

    e.login_as(e.ids.other_teacher, "TEACHER")
    denied = e.client.get(url)
    assert denied.status_code == 404
