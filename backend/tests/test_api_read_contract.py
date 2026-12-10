"""Pruebas de consultas administrativas de movimientos, saldos y eventos de auditoría.

Contrato HTTP de consulta, filtros, paginacion y permisos de Karma FPGB.

Reutiliza la fixture ``environment``: SQLite temporal con las migraciones
reales, sin tocar ``backend/karma_fpgb.db``.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU21, RF20, RF45, RNF06, BR11"""

import pytest
from sqlalchemy import select

from app.models import Enrollment, TeachingAssignment
from tests.test_karma_end_to_end import environment, movement_payload


WRITE_HEADERS = {"X-Karma-Request": "1"}


def register_movement(e, behavior_id, *, enrollment_id=None):
    """Da de alta un movimiento mediante la API docente."""
    payload = movement_payload(e.ids, behavior_id)
    if enrollment_id is not None:
        payload["enrollment_id"] = enrollment_id

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=payload,
        headers=WRITE_HEADERS,
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_teacher_history_pagination_and_order(environment):
    """La paginacion no duplica movimientos y conserva un total global."""
    e = environment
    ids = [
        register_movement(e, e.ids.positive),
        register_movement(e, e.ids.negative),
        register_movement(e, e.ids.positive),
    ]
    endpoint = f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions"

    first = e.client.get(endpoint, params={"offset": 0, "limit": 2})
    second = e.client.get(endpoint, params={"offset": 2, "limit": 2})
    empty = e.client.get(endpoint, params={"offset": 3, "limit": 2})

    for response in (first, second, empty):
        assert response.status_code == 200, response.text
        assert response.json()["total"] == 3

    assert [item["id"] for item in first.json()["items"]] == ids[::-1][:2]
    assert [item["id"] for item in second.json()["items"]] == ids[::-1][2:]
    assert empty.json()["items"] == []

    # El historial no debe revelar la clave tecnica de idempotencia.
    assert all("idempotency_key" not in item for item in first.json()["items"])


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
    ],
)
def test_teacher_history_invalid_pagination_returns_422(environment, params):
    """La paginación inválida se rechaza con HTTP 422."""
    e = environment
    response = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions",
        params=params,
    )
    assert response.status_code == 422, response.text


def test_admin_movement_filters_are_combined(environment):
    """Supervision de todos los grupos con filtros acumulativos."""
    e = environment
    positive_a = register_movement(e, e.ids.positive)
    negative_a = register_movement(e, e.ids.negative)

    e.login_as(e.ids.other_teacher, "TEACHER")
    positive_b = register_movement(
        e, e.ids.positive, enrollment_id=e.ids.other_enrollment
    )

    e.login_as(e.ids.teacher, "TEACHER")
    cancelled = e.client.post(
        f"/api/teacher/karma-transactions/{negative_a}/cancel",
        json={"reason": "Anotacion duplicada durante la practica"},
        headers=WRITE_HEADERS,
    )
    assert cancelled.status_code == 200, cancelled.text

    e.login_as(e.ids.admin, "ADMINISTRATOR")
    endpoint = "/api/admin/karma-transactions"

    cases = [
        ({}, 3, {positive_a, negative_a, positive_b}),
        ({"group_id": e.ids.group}, 2, {positive_a, negative_a}),
        ({"group_id": e.ids.other_group}, 1, {positive_b}),
        ({"teacher_user_id": e.ids.other_teacher}, 1, {positive_b}),
        ({"behavior_id": e.ids.negative}, 1, {negative_a}),
        ({"academic_year": "2026-2027"}, 3, {positive_a, negative_a, positive_b}),
        ({"academic_year": "2025-2026"}, 0, set()),
        ({"is_cancelled": "true"}, 1, {negative_a}),
        ({"is_cancelled": "false"}, 2, {positive_a, positive_b}),
        ({"group_id": e.ids.other_group, "is_cancelled": "true"}, 0, set()),
    ]

    for params, expected_total, expected_ids in cases:
        response = e.client.get(endpoint, params=params)
        assert response.status_code == 200, (params, response.text)
        data = response.json()
        assert data["total"] == expected_total, params
        assert {item["id"] for item in data["items"]} == expected_ids, params

    with e.session() as db:
        student_id = db.get(Enrollment, e.ids.enrollment).student_id
    student_filter = e.client.get(endpoint, params={"student_id": student_id})
    assert student_filter.status_code == 200
    assert {item["id"] for item in student_filter.json()["items"]} == {
        positive_a, negative_a
    }

    details = e.client.get(f"{endpoint}/{negative_a}")
    assert details.status_code == 200
    assert details.json()["is_cancelled"] is True
    assert e.client.get(f"{endpoint}/999999").status_code == 404


def test_admin_audit_filter_pagination_and_order(environment):
    """El auditor puede filtrar y paginar eventos sin alterar la base."""
    e = environment
    movements = [register_movement(e, e.ids.positive) for _ in range(3)]

    e.login_as(e.ids.admin, "ADMINISTRATOR")
    endpoint = "/api/admin/audit-logs"
    base = {"entity_type": "KarmaTransaction", "action": "CREATE", "limit": 2}

    first = e.client.get(endpoint, params={**base, "offset": 0})
    second = e.client.get(endpoint, params={**base, "offset": 2})
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    assert first.json()["total"] == second.json()["total"] == 3

    first_ids = [item["id"] for item in first.json()["items"]]
    second_ids = [item["id"] for item in second.json()["items"]]
    assert len(first_ids) == 2 and len(second_ids) == 1
    assert first_ids + second_ids == sorted(first_ids + second_ids, reverse=True)

    by_user = e.client.get(endpoint, params={**base, "user_id": e.ids.teacher})
    assert by_user.status_code == 200
    assert by_user.json()["total"] == 3

    by_entity = e.client.get(
        endpoint,
        params={"entity_type": "KarmaTransaction", "entity_id": movements[0]},
    )
    assert by_entity.status_code == 200
    assert by_entity.json()["total"] == 1

    no_cancellations = e.client.get(endpoint, params={"action": "CANCEL"})
    assert no_cancellations.status_code == 200
    assert no_cancellations.json()["total"] == 0


def test_admin_reads_inactive_enrollment_teacher_cannot(environment):
    """La supervision administrativa incluye historicos/inactivos."""
    e = environment
    register_movement(e, e.ids.positive)

    with e.session() as db:
        enrollment = db.get(Enrollment, e.ids.enrollment)
        enrollment.is_active = False
        db.commit()

    endpoint = f"/api/admin/enrollments/{e.ids.enrollment}/karma-summary"
    e.login_as(e.ids.admin, "ADMINISTRATOR")
    admin_response = e.client.get(endpoint)
    assert admin_response.status_code == 200, admin_response.text
    assert admin_response.json()["current_karma"] == 106

    e.login_as(e.ids.teacher, "TEACHER")
    teacher_response = e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    )
    assert teacher_response.status_code == 404


@pytest.mark.parametrize("role", ["TEACHER", "STUDENT"])
def test_non_admin_cannot_read_global_reports(environment, role):
    """Supervision global y auditoria exclusivas de administracion."""
    e = environment
    e.login_as(e.ids.teacher if role == "TEACHER" else 999, role)

    for endpoint in (
        "/api/admin/karma-transactions",
        "/api/admin/audit-logs",
        f"/api/admin/enrollments/{e.ids.enrollment}/karma-summary",
    ):
        response = e.client.get(endpoint)
        assert response.status_code == 403, (endpoint, response.text)

    if role == "STUDENT":
        assert e.client.get("/api/teacher/groups").status_code == 403


def test_disabling_assignment_revokes_group_reads(environment):
    """Un profesor pierde acceso al desactivarse su asignacion docente."""
    e = environment
    register_movement(e, e.ids.positive)

    assert e.client.get("/api/teacher/groups").status_code == 200

    with e.session() as db:
        assignment = db.scalar(
            select(TeachingAssignment).where(
                TeachingAssignment.group_id == e.ids.group,
                TeachingAssignment.teacher_user_id == e.ids.teacher,
            )
        )
        assert assignment is not None
        assignment.is_active = False
        db.commit()

    groups = e.client.get("/api/teacher/groups")
    assert groups.status_code == 200
    assert groups.json() == []

    assert e.client.get(
        f"/api/teacher/groups/{e.ids.group}/students"
    ).status_code == 404
    assert e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    ).status_code == 404
    assert e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-transactions"
    ).status_code == 404

    response = e.client.post(
        "/api/teacher/karma-transactions",
        json=movement_payload(e.ids, e.ids.positive),
        headers=WRITE_HEADERS,
    )
    assert response.status_code == 403, response.text


@pytest.mark.parametrize(
    "params",
    [
        {"group_id": 0},
        {"limit": 101},
        {"offset": -1},
    ],
)
def test_admin_invalid_report_filters_return_422(environment, params):
    """La consulta administrativa rechaza filtros inválidos con HTTP 422."""
    e = environment
    e.login_as(e.ids.admin, "ADMINISTRATOR")
    response = e.client.get("/api/admin/karma-transactions", params=params)
    assert response.status_code == 422, response.text
