"""Pruebas de identidad del grupo, curso académico y estado operativo.

CU15: cambio de nombre de un grupo con control de unicidad y auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU15, RF04, BR02"""
import pytest
from sqlalchemy import select

from app.models import AuditLog, Group
from app.schemas.group import GroupUpdate
from app.services import group_service
from app.services.group_service import GroupConflictError
from tests.test_group_summary_cu08 import populated_group


def test_group_update_schema_normalizes_and_rejects_invalid_names():
    """El esquema normaliza el nombre del grupo y rechaza valores inválidos."""
    assert GroupUpdate(name="  1r informàtica  ").name == "1R INFORMÀTICA"
    with pytest.raises(ValueError):
        GroupUpdate(name="   ")


def test_rename_group_preserves_relationships_and_audits(populated_group, monkeypatch):
    """Cambiar el nombre conserva relaciones y registra la operación."""
    from app.services import teacher_group_service
    monkeypatch.setattr(group_service, "SessionLocal", teacher_group_service.SessionLocal)
    teacher_id, _, group_id, _, _ = populated_group
    updated = group_service.update_group(
        group_id, GroupUpdate(name="grup nou"), teacher_id,
    )
    assert updated.name == "GRUP NOU"
    assert updated.id == group_id
    assert updated.academic_year == "2026-2027"
    with teacher_group_service.SessionLocal() as db:
        group = db.get(Group, group_id)
        assert len(group.enrollments) == 3
        assert len(group.teaching_assignments) == 1
        log = db.scalar(select(AuditLog).where(
            AuditLog.entity_type == "Group",
            AuditLog.entity_id == group_id,
            AuditLog.action == "UPDATE",
        ))
        assert log is not None
        assert log.old_values["name"] == "Primer"
        assert log.new_values["name"] == "GRUP NOU"


def test_rename_group_rejects_duplicate(populated_group, monkeypatch):
    """Se rechaza duplicar el nombre de grupo."""
    from app.services import teacher_group_service
    monkeypatch.setattr(group_service, "SessionLocal", teacher_group_service.SessionLocal)
    teacher_id, _, group_id, empty_id, _ = populated_group
    with pytest.raises(GroupConflictError):
        group_service.update_group(
            group_id, GroupUpdate(name="Buit"), teacher_id,
        )
    with teacher_group_service.SessionLocal() as db:
        assert db.get(Group, group_id).name == "Primer"
        assert db.get(Group, empty_id).name == "Buit"
