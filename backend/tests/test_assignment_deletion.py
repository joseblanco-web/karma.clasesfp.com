"""Prueba las reglas de borrado con SQLite temporal y migraciones reales."""

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import AuditLog, Enrollment, KarmaTransaction, TeachingAssignment
from app.services import teaching_assignment_service
from tests.test_karma_end_to_end import environment, movement_payload


HEADERS = {"X-Karma-Request": "1"}
PATH = "/api/admin/teaching-assignments"


@pytest.fixture
def scenario(environment, monkeypatch):
    e = environment
    monkeypatch.setattr(teaching_assignment_service, "SessionLocal", e.session)
    with e.session.begin() as db:
        assignment = TeachingAssignment(teacher_user_id=e.ids.other_teacher, group_id=e.ids.group)
        db.add(assignment)
        db.flush()
        assignment_id = assignment.id
    return e, assignment_id


def record(e, teacher, enrollment):
    e.login_as(teacher, "TEACHER")
    payload = movement_payload(e.ids, e.ids.positive)
    payload["enrollment_id"] = enrollment
    response = e.client.post("/api/teacher/karma-transactions", json=payload, headers=HEADERS)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_delete_unused_assignment_in_group_with_enrollment(scenario):
    e, assignment_id = scenario
    record(e, e.ids.teacher, e.ids.enrollment)
    record(e, e.ids.other_teacher, e.ids.other_enrollment)
    path = f"{PATH}/{assignment_id}"
    assert e.client.delete(path, headers=HEADERS).status_code == 403
    e.login_as(e.ids.admin, "ADMINISTRATOR")
    items = {item["id"]: item for item in e.client.get(PATH).json()}
    assert items[assignment_id]["can_delete"] is True
    assert items[assignment_id]["academic_year"] == "2026-2027"
    response = e.client.delete(path, headers=HEADERS)
    assert response.status_code == 204
    assert response.content == b""
    with e.session() as db:
        assert db.get(TeachingAssignment, assignment_id) is None
        assert db.get(Enrollment, e.ids.enrollment) is not None
        assert len(db.scalars(select(KarmaTransaction)).all()) == 2
        audit = db.scalar(select(AuditLog).where(
            AuditLog.entity_type == "TeachingAssignment",
            AuditLog.entity_id == assignment_id,
        ))
        assert audit.new_values == {"deleted": True}


@pytest.mark.parametrize("as_canceller", [False, True])
def test_activity_blocks_deletion_even_after_enrollment_is_inactive(scenario, as_canceller):
    e, assignment_id = scenario
    movement_id = record(e, e.ids.teacher if as_canceller else e.ids.other_teacher, e.ids.enrollment)
    with e.session.begin() as db:
        movement = db.get(KarmaTransaction, movement_id)
        movement.is_cancelled = True
        movement.cancelled_by_user_id = e.ids.other_teacher if as_canceller else e.ids.teacher
        movement.cancelled_at = movement.created_at
        movement.cancellation_reason = "Anulación de prueba"
        db.flush()
        db.get(Enrollment, e.ids.enrollment).is_active = False
    e.login_as(e.ids.admin, "ADMINISTRATOR")
    items = {item["id"]: item for item in e.client.get(PATH).json()}
    assert items[assignment_id]["can_delete"] is False
    path = f"{PATH}/{assignment_id}"
    blocked = e.client.delete(path, headers=HEADERS)
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "ASSIGNMENT_HAS_ACTIVITY"
    assert isinstance(blocked.json()["detail"], str)
    with pytest.raises(IntegrityError, match="deletion prohibited while used"):
        with e.session.begin() as db:
            db.connection().exec_driver_sql("DELETE FROM teaching_assignment WHERE id = ?", (assignment_id,))
    expected = {key: items[assignment_id][key] for key in ("id", "teacher_user_id", "group_id", "is_active")}
    response = e.client.post(f"{path}/deactivate", headers=HEADERS, json={"expected": expected})
    assert response.status_code == 200
    assert response.json()["is_active"] is False
    with e.session() as db:
        assert db.get(KarmaTransaction, movement_id).is_cancelled
        assert db.get(Enrollment, e.ids.enrollment).is_active is False
