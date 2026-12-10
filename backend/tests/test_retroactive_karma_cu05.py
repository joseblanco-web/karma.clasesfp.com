"""Pruebas de registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta.

CU05: registro retroactivo, zonas horarias, límites, auditoría e idempotencia.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21"""
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import select

from app.models import AuditLog, KarmaTransaction
from tests.test_karma_end_to_end import environment, movement_payload


HEADERS = {"X-Karma-Request": "1"}
URL = "/api/teacher/karma-transactions"


def test_retroactive_timestamp_preserves_occurrence_and_creation(environment):
    """El registro retroactivo conserva tanto la fecha de conducta como la de creación."""
    e = environment
    payload = movement_payload(e.ids, e.ids.positive)
    payload["occurred_at"] = "2026-09-15T13:25:00+02:00"
    response = e.client.post(URL, json=payload, headers=HEADERS)
    assert response.status_code == 201, response.text
    movement = response.json()
    assert movement["occurred_at"] == "2026-09-15T11:25:00.000000Z"
    assert movement["created_at"] > movement["occurred_at"]

    with e.session() as db:
        audit = db.scalar(select(AuditLog).where(
            AuditLog.action == "CREATE",
            AuditLog.entity_type == "KarmaTransaction",
            AuditLog.entity_id == movement["id"],
        ))
        assert audit is not None
        assert audit.new_values["occurred_at"] == movement["occurred_at"]
        assert audit.new_values["created_at"] == movement["created_at"]


def test_retry_same_date_is_idempotent_but_different_date_conflicts(environment):
    """Una repetición con la misma fecha es idempotente y una fecha distinta entra en conflicto."""
    e = environment
    key = str(uuid4())
    payload = movement_payload(e.ids, e.ids.positive, key=key)
    payload["occurred_at"] = "2026-09-15T10:00:00Z"
    first = e.client.post(URL, json=payload, headers=HEADERS)
    second = e.client.post(URL, json=payload, headers=HEADERS)
    assert first.status_code == 201, first.text
    assert second.status_code == 200, second.text
    assert second.json()["id"] == first.json()["id"]

    changed = {**payload, "occurred_at": "2026-09-14T10:00:00Z"}
    conflict = e.client.post(URL, json=changed, headers=HEADERS)
    assert conflict.status_code == 409, conflict.text
    with e.session() as db:
        assert len(db.scalars(select(KarmaTransaction)).all()) == 1


def test_future_or_timezone_naive_date_is_rejected(environment):
    """Se rechazan fechas futuras o sin zona horaria."""
    e = environment
    future = movement_payload(e.ids, e.ids.positive)
    future["occurred_at"] = (datetime.now(timezone.utc) +
                              timedelta(days=2)).isoformat()
    rejected = e.client.post(URL, json=future, headers=HEADERS)
    assert rejected.status_code == 422, rejected.text

    naive = movement_payload(e.ids, e.ids.positive)
    naive["occurred_at"] = "2026-09-15T10:00:00"
    rejected_naive = e.client.post(URL, json=naive, headers=HEADERS)
    assert rejected_naive.status_code == 422, rejected_naive.text

    with e.session() as db:
        assert db.scalars(select(KarmaTransaction)).all() == []


def test_default_registration_remains_current_and_retryable(environment):
    """El registro sin fecha expresa usa el momento actual y admite reintentos."""
    e = environment
    payload = movement_payload(e.ids, e.ids.positive)
    first = e.client.post(URL, json=payload, headers=HEADERS)
    second = e.client.post(URL, json=payload, headers=HEADERS)
    assert first.status_code == 201, first.text
    assert first.json()["occurred_at"] == first.json()["created_at"]
    assert second.status_code == 200, second.text
    assert second.json()["id"] == first.json()["id"]
