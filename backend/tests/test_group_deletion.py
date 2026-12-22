"""Borrado administrativo de grupos sobre una base SQLite temporal migrada."""

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import AuditLog, Enrollment, Group, Student, TeachingAssignment
from app.services import group_service
from tests.test_karma_end_to_end import environment


ORIGIN_HEADERS = {"X-Karma-Request": "1"}


@pytest.fixture
def admin_environment(environment, monkeypatch):
    monkeypatch.setattr(group_service, "SessionLocal", environment.session)
    environment.login_as(environment.ids.admin, "ADMINISTRATOR")
    return environment


def test_delete_empty_group_audits_and_preserves_other_groups(admin_environment):
    e = admin_environment
    payload = {"name": "VACÍO", "academic_year": "2026-2027"}
    created = e.client.post("/api/admin/groups", json=payload, headers=ORIGIN_HEADERS)
    assert created.status_code == 201
    group_id = created.json()["id"]
    path = f"/api/admin/groups/{group_id}"
    groups = {item["id"]: item for item in e.client.get("/api/admin/groups").json()}
    assert groups[group_id]["can_delete"] is True
    assert groups[e.ids.group]["can_delete"] is False

    e.login_as(e.ids.teacher, "TEACHER")
    assert e.client.delete(path, headers=ORIGIN_HEADERS).status_code == 403
    e.login_as(e.ids.admin, "ADMINISTRATOR")
    assert e.client.delete(path).status_code == 403
    deleted = e.client.delete(path, headers=ORIGIN_HEADERS)
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert "content-type" not in deleted.headers
    assert e.client.delete(path, headers=ORIGIN_HEADERS).status_code == 404

    recreated = e.client.post("/api/admin/groups", json=payload, headers=ORIGIN_HEADERS)
    assert recreated.status_code == 201
    assert recreated.json()["id"] != group_id
    with e.session() as db:
        assert db.get(Group, group_id) is None
        assert db.get(Group, e.ids.group) is not None
        audit = db.scalar(select(AuditLog).where(
            AuditLog.entity_type == "Group",
            AuditLog.entity_id == group_id,
            AuditLog.action == "UPDATE",
        ))
        assert audit.user_id == e.ids.admin
        assert audit.old_values["name"] == payload["name"]
        assert audit.new_values == {"deleted": True}


@pytest.mark.parametrize("linked_model", [Enrollment, TeachingAssignment])
def test_inactive_links_block_deletion_and_survive_deactivation(admin_environment, linked_model):
    e = admin_environment
    with e.session.begin() as db:
        group = Group(name="CON VÍNCULO", academic_year="2026-2027")
        db.add(group)
        db.flush()
        group_id = group.id

    groups = {item["id"]: item for item in e.client.get("/api/admin/groups").json()}
    assert groups[group_id]["can_delete"] is True

    # El vínculo aparece después de consultar el botón en la interfaz.
    with e.session.begin() as db:
        if linked_model is Enrollment:
            student = Student(first_name="Prueba", last_name="Grupos")
            db.add(student)
            db.flush()
            link = Enrollment(
                group_id=group_id, student_id=student.id, alias="TEST01",
                initial_karma=100, is_active=False,
            )
        else:
            link = TeachingAssignment(
                group_id=group_id, teacher_user_id=e.ids.teacher, is_active=False,
            )
        db.add(link)
        db.flush()
        link_id = link.id

    path = f"/api/admin/groups/{group_id}"
    blocked = e.client.delete(path, headers=ORIGIN_HEADERS)
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "GROUP_HAS_DEPENDENCIES"
    assert isinstance(blocked.json()["detail"], str)
    groups = {item["id"]: item for item in e.client.get("/api/admin/groups").json()}
    assert groups[group_id]["can_delete"] is False
    with pytest.raises(IntegrityError, match="deletion prohibited while linked"):
        with e.session.begin() as db:
            db.connection().exec_driver_sql('DELETE FROM "group" WHERE id = ?', (group_id,))

    response = e.client.post(f"{path}/deactivate", headers=ORIGIN_HEADERS, json={"expected_active": True})
    assert response.status_code == 200
    assert response.json()["is_active"] is False
    with e.session() as db:
        link = db.get(linked_model, link_id)
        assert link.group_id == group_id
        assert link.is_active is False
