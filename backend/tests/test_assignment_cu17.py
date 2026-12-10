"""Pruebas de asignaciones que delimitan en qué grupos puede operar una cuenta docente.

CU17: una asignación solo se puede reactivar si el grupo está activo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU17, RF32, RF33, BR06"""
import pytest
from sqlalchemy import select

from app.models import Group, TeachingAssignment
from app.schemas.teaching_assignment import TeachingAssignmentRead
from app.services import group_service, teacher_group_service, teaching_assignment_service
from app.services.teaching_assignment_service import AssignmentConflictError
from tests.test_group_summary_cu08 import populated_group


def test_reactivation_requires_active_group(populated_group, monkeypatch):
    """Una asignación solo puede reactivarse cuando el grupo vuelve a estar activo."""
    teacher_id, _, group_id, _, _ = populated_group
    Session = teacher_group_service.SessionLocal
    monkeypatch.setattr(group_service, "SessionLocal", Session)
    monkeypatch.setattr(teaching_assignment_service, "SessionLocal", Session)

    with Session() as db:
        assignment = db.scalar(select(TeachingAssignment).where(
            TeachingAssignment.group_id == group_id,
            TeachingAssignment.teacher_user_id == teacher_id,
        ))
        assignment_id = assignment.id
        expected = TeachingAssignmentRead.model_validate(assignment)

    disabled = teaching_assignment_service.set_assignment_active(
        assignment_id, False, expected, teacher_id,
    )
    assert disabled.is_active is False
    group_service.set_group_active(group_id, False, True, teacher_id)

    with pytest.raises(AssignmentConflictError, match="grupo desactivado"):
        teaching_assignment_service.set_assignment_active(
            assignment_id, True, disabled, teacher_id,
        )

    with Session() as db:
        assert db.get(TeachingAssignment, assignment_id).is_active is False
        assert db.get(Group, group_id).is_active is False

    group_service.set_group_active(group_id, True, False, teacher_id)
    enabled = teaching_assignment_service.set_assignment_active(
        assignment_id, True, disabled, teacher_id,
    )
    assert enabled.is_active is True
