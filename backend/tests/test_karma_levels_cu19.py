"""Pruebas de intervalos de nivel, límites inclusivos y privilegios aplicables al saldo vigente.

CU19: niveles coherentes, intervalos consecutivos y modificación atómica segura.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU19, RF12, RF13, RF14, BR12, BR13, BR14"""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.models import AuditLog, Enrollment, KarmaLevel, Student, User
from app.services.karma_level_service import (
    KarmaLevelConfigurationError,
    find_karma_level,
    find_next_karma_level,
    validate_level_coverage,
)
from tests.test_karma_end_to_end import environment, movement_payload
from app.api import admin_levels_37_3
from app.services import teacher_group_summary_service


def four_levels():
    """Construye cuatro niveles de prueba para comprobar límites e intervalos abiertos."""
    return [
        SimpleNamespace(name="Impuls", min_points=None, max_points=79),
        SimpleNamespace(name="En marxa", min_points=80, max_points=119),
        SimpleNamespace(name="Consolidació", min_points=120, max_points=159),
        SimpleNamespace(name="Referent", min_points=160, max_points=None),
    ]


@pytest.mark.parametrize(("score", "expected"), [
    (-999, "Impuls"), (0, "Impuls"), (79, "Impuls"),
    (80, "En marxa"), (100, "En marxa"), (119, "En marxa"),
    (120, "Consolidació"), (159, "Consolidació"),
    (160, "Referent"), (9999, "Referent"),
])
def test_levels_at_inclusive_boundaries(score, expected):
    """Los límites del intervalo son inclusivos."""
    assert find_karma_level(score, four_levels()).name == expected


def test_next_level_is_dynamic():
    """El nivel siguiente se determina usando los intervalos vigentes."""
    assert find_next_karma_level(100, four_levels()).name == "Consolidació"
    assert find_next_karma_level(160, four_levels()) is None


@pytest.mark.parametrize("ranges", [
    [],
    [(0, None)],
    [(None, 79), (81, None)],
    [(None, 80), (80, None)],
    [(None, None), (80, None)],
    [(None, 79), (None, None)],
    [(None, 79), (80, 100)],
    [(None, 79), (80, 78), (79, None)],
])
def test_gap_overlap_and_invalid_extremes_are_rejected(ranges):
    """Se rechazan huecos, solapamientos y extremos inválidos."""
    levels = [SimpleNamespace(min_points=a, max_points=b) for a, b in ranges]
    with pytest.raises(KarmaLevelConfigurationError):
        validate_level_coverage(levels)


def test_teacher_student_and_ranking_share_level_and_cancel_update(environment, monkeypatch):
    """Las vistas docente, personal y de clasificación reflejan el nivel después de anular."""
    e = environment
    monkeypatch.setattr(teacher_group_summary_service, 'SessionLocal', e.session)
    with e.session() as db:
        initial = db.scalar(select(KarmaLevel))
        initial.name, initial.max_points, initial.visual_indicator = "Impuls", 79, "🌱"
        db.add_all([
            KarmaLevel(name="En marxa", min_points=80, max_points=119,
                       visual_indicator="🚀", privileges="Tria l'ordre dels reptes"),
            KarmaLevel(name="Consolidació", min_points=120, max_points=159,
                       visual_indicator="⭐"),
            KarmaLevel(name="Referent", min_points=160, max_points=None,
                       visual_indicator="🏆"),
        ])
        student_user = User(
            email="alumne-nivell@example.com", role="STUDENT",
            first_name="Alumno", last_name="Prova", password_hash="dummy",
            is_active=True, must_change_password=False, session_version=1,
        )
        db.add(student_user)
        db.flush()
        enrollment = db.get(Enrollment, e.ids.enrollment)
        assert enrollment is not None
        student = db.get(Student, enrollment.student_id)
        assert student is not None
        student.user_id = student_user.id
        db.commit()
        student_user_id = student_user.id

    group_list = e.client.get(f"/api/teacher/groups/{e.ids.group}/students")
    assert group_list.status_code == 200, group_list.text
    first = group_list.json()[0]
    assert first["level_name"] == "En marxa"
    assert first["level_indicator"] == "🚀"

    summary = e.client.get(f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary")
    assert summary.status_code == 200, summary.text
    assert summary.json()["level_name"] == "En marxa"
    assert summary.json()["level_privileges"] == "Tria l'ordre dels reptes"

    for _ in range(4):
        movement = e.client.post(
            "/api/teacher/karma-transactions",
            json=movement_payload(e.ids, e.ids.positive, key=str(uuid4())),
            headers={"X-Karma-Request": "1"},
        )
        assert movement.status_code == 201, movement.text
        last_movement_id = movement.json()["id"]

    summary = e.client.get(f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary")
    assert summary.json()["current_karma"] == 124
    assert summary.json()["level_name"] == "Consolidació"

    ranking = e.client.get(f"/api/rankings/groups/{e.ids.group}")
    assert ranking.status_code == 200, ranking.text
    ranked = next(row for row in ranking.json()["entries"] if row["points"] == 124)
    assert ranked["level_name"] == "Consolidació"

    cancelled = e.client.post(
        f"/api/teacher/karma-transactions/{last_movement_id}/cancel",
        json={"reason": "Registre de prova que cal anular"},
        headers={"X-Karma-Request": "1"},
    )
    assert cancelled.status_code == 200, cancelled.text
    assert e.client.get(
        f"/api/teacher/enrollments/{e.ids.enrollment}/karma-summary"
    ).json()["level_name"] == "En marxa"

    group_summary = e.client.get(f"/api/teacher/groups/{e.ids.group}/summary")
    assert group_summary.status_code == 200, group_summary.text
    distribution = {item["level_name"]: item["students"] for item in
                    group_summary.json()["level_distribution"]}
    assert distribution["En marxa"] == 1
    assert distribution["Consolidació"] == 0

    e.login_as(e.ids.admin, "ADMINISTRATOR")
    admin_summary = e.client.get(f"/api/admin/enrollments/{e.ids.enrollment}/karma-summary")
    assert admin_summary.status_code == 200, admin_summary.text
    assert admin_summary.json()["level_name"] == "En marxa"

    e.login_as(student_user_id, "STUDENT")
    own = e.client.get("/api/student/me/karma-summary")
    assert own.status_code == 200, own.text
    assert own.json()["current_karma"] == 118
    assert own.json()["level"]["name"] == "En marxa"
    assert own.json()["next_level"]["name"] == "Consolidació"
    assert own.json()["level"]["privileges"] == "Tria l'ordre dels reptes"


def test_atomic_level_intervals_and_failed_gap_do_not_change_database(environment, monkeypatch):
    """Un cambio de intervalos inválido no deja escrituras parciales."""
    e = environment
    monkeypatch.setattr(admin_levels_37_3, "SessionLocal", e.session)
    e.login_as(e.ids.admin, "ADMINISTRATOR")

    with e.session() as db:
        existing = db.scalar(select(KarmaLevel))
        id_initial = existing.id

    expected = [{"id": id_initial, "min_points": None, "max_points": None}]
    changes = [{"id": id_initial, "min_points": None, "max_points": 79}]
    additions = [
        {"name": "En marxa", "min_points": 80, "max_points": 119,
         "visual_indicator": "🚀", "description": None, "privileges": None},
        {"name": "Consolidació", "min_points": 120, "max_points": 159,
         "visual_indicator": "⭐", "description": None, "privileges": None},
        {"name": "Referent", "min_points": 160, "max_points": None,
         "visual_indicator": "🏆", "description": None, "privileges": None},
    ]
    endpoint = "/api/admin/levels/intervals"
    headers = {"X-Karma-Request": "1"}
    response = e.client.put(endpoint, json={
        "expected": expected, "changes": changes, "additions": additions,
    }, headers=headers)
    assert response.status_code == 200, response.text
    items = response.json()
    assert len(items) == 4
    with e.session() as db:
        assert len(db.scalars(select(KarmaLevel)).all()) == 4
        assert db.scalar(select(AuditLog).where(AuditLog.entity_type == "KarmaLevel"))

    before = [
        {"id": row["id"], "min_points": row["min_points"], "max_points": row["max_points"]}
        for row in items
    ]
    after = [dict(row) for row in before]
    after[0]["max_points"] = 89
    after[1]["min_points"] = 90
    boundary = e.client.put(endpoint, json={
        "expected": before, "changes": after,
    }, headers=headers)
    assert boundary.status_code == 200, boundary.text

    invalid = [dict(row) for row in after]
    invalid[0]["max_points"] = 88  # El saldo 89 se quedaría sin nivel.
    failed = e.client.put(endpoint, json={
        "expected": after, "changes": invalid,
    }, headers=headers)
    assert failed.status_code == 422, failed.text
    with e.session() as db:
        actual = db.scalars(select(KarmaLevel).order_by(KarmaLevel.id)).all()
        assert actual[0].max_points == 89
        assert actual[1].min_points == 90

    stale = e.client.put(endpoint, json={
        "expected": before, "changes": after,
    }, headers=headers)
    assert stale.status_code == 409, stale.text

    e.login_as(e.ids.teacher, "TEACHER")
    forbidden = e.client.put(endpoint, json={
        "expected": after, "changes": after,
    }, headers=headers)
    assert forbidden.status_code == 403
