"""Pruebas de curso actual, saldo inicial de nuevas matrículas y modalidad de clasificación.

CU20: PATCH detecta instantáneas obsoletas y registra una entrada de auditoría.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU20, RF34, RF42, BR07, BR18, BR20, RNF16"""
import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.api.admin_system_37_3 import SystemChanges, SystemRead, patch_system
from app.models import AuditLog, SystemSettings
from app.services import teacher_group_service
from tests.test_group_summary_cu08 import populated_group


def test_settings_atomic_update_and_stale_rejection(populated_group):
    """La actualización es atómica y rechaza una configuración previa obsoleta."""
    admin_id, _, _, _, _ = populated_group
    Session = teacher_group_service.SessionLocal
    with Session() as db:
        original = SystemRead.model_validate(db.get(SystemSettings, 1))
        result = patch_system(
            SystemChanges(expected=original, initial_karma=75),
            db=db,
            admin=type("Admin", (), {"id": admin_id})(),
        )
        assert result.initial_karma == 75

    with Session() as db:
        with pytest.raises(HTTPException) as error:
            patch_system(
                SystemChanges(expected=original, ranking_mode="NOMINAL"),
                db=db,
                admin=type("Admin", (), {"id": admin_id})(),
            )
        assert error.value.status_code == 409
        settings = db.get(SystemSettings, 1)
        assert settings.initial_karma == 75
        assert settings.ranking_mode == "DISABLED"
        audits = db.scalars(select(AuditLog).where(
            AuditLog.entity_type == "SystemSettings",
        )).all()
        assert len(audits) == 1
        assert audits[0].old_values["initial_karma"] == original.initial_karma
        assert audits[0].new_values["initial_karma"] == 75


def test_settings_expected_snapshot_is_required():
    """La escritura requiere la instantánea esperada."""
    with pytest.raises(ValueError):
        SystemChanges(initial_karma=75)
    with pytest.raises(ValueError):
        SystemChanges(expected=SystemRead(
            current_academic_year="2026-2027",
            initial_karma=50,
            ranking_mode="DISABLED",
        ))
