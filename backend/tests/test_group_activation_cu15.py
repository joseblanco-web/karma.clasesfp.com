"""Pruebas de identidad del grupo, curso académico y estado operativo.

CU15: activación reversible de los grupos, conservación de relaciones y auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU15, RF04, BR02"""
import pytest
from sqlalchemy import select
from app.models import Group, AuditLog, Enrollment, TeachingAssignment
from app.services import group_service, teacher_group_service
from app.services.group_service import GroupConflictError
from tests.test_group_summary_cu08 import populated_group


@pytest.fixture
def group_db(populated_group, monkeypatch):
    """Prepara el escenario de identidad del grupo, curso académico y estado operativo."""
    monkeypatch.setattr(group_service, "SessionLocal", teacher_group_service.SessionLocal)
    return populated_group


def test_disable_and_enable_preserve_enrollments_and_teaching_assignments(group_db):
    """Desactivar y reactivar un grupo conserva sus matrículas y asignaciones."""
    teacher_id, _, group_id, _, _ = group_db
    disabled = group_service.set_group_active(group_id, False, True, teacher_id)
    assert disabled.is_active is False
    with teacher_group_service.SessionLocal() as db:
        group = db.get(Group, group_id)
        assert len(group.enrollments) == 3
        assert len(group.teaching_assignments) == 1
        assert db.scalar(select(Enrollment).where(Enrollment.group_id == group_id)) is not None
        assert db.scalar(select(TeachingAssignment).where(TeachingAssignment.group_id == group_id)) is not None
        assert db.scalar(select(AuditLog).where(
            AuditLog.entity_type == "Group",
            AuditLog.entity_id == group_id,
            AuditLog.action == "UPDATE",
        )) is not None

    with pytest.raises(GroupConflictError):
        group_service.set_group_active(group_id, True, True, teacher_id)

    restored = group_service.set_group_active(group_id, True, False, teacher_id)
    assert restored.is_active is True


def test_inactive_group_is_hidden_from_teacher(group_db):
    """Un grupo inactivo queda fuera de las consultas docentes."""
    teacher_id, _, group_id, _, _ = group_db
    group_service.set_group_active(group_id, False, True, teacher_id)
    groups = teacher_group_service.get_teacher_groups(teacher_id)
    assert group_id not in {group.id for group in groups}
    with pytest.raises(teacher_group_service.TeacherGroupNotAvailableError):
        teacher_group_service.get_teacher_group_students(group_id, teacher_id)
