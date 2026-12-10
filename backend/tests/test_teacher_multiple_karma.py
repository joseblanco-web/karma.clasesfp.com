"""Pruebas de registro idempotente de una conducta con la puntuación y el nombre vigentes en el momento del alta.

Contrato de los POST individuales usados por el registro múltiple de React.

No introduce un endpoint masivo: se comprueba el comportamiento real de
un POST por matrícula y sus claves de idempotencia independientes.
Las pruebas se ejecutan sobre la SQLite temporal de la suite existente.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU05, RF07, RF08, RF09, RF22, BR05, BR06, BR09, BR10, RNF21"""
from uuid import uuid4

from sqlalchemy import func, select

from app.models import AuditLog, Enrollment, KarmaTransaction, Student
from tests.test_karma_end_to_end import environment  # noqa: F401 (fixture de pytest)


HEADERS = {"X-Karma-Request": "1"}

# TODO(PEC2): añadir un escenario de carga separado para RNF10 que combine consultas
# del listado y registros simultáneos de un grupo y cuente las respuestas de un segundo o más.


def add_second_enrollment(e):
    """Añade una segunda matrícula para comparar operaciones independientes."""
    with e.session() as db:
        student = Student(
            first_name="Segon", last_name="Alumno", nia=f"BULK-{uuid4()}"
        )
        db.add(student)
        db.flush()
        enrollment = Enrollment(
            student_id=student.id,
            group_id=e.ids.group,
            alias="SegonAlias",
            initial_karma=100,
            is_active=True,
        )
        db.add(enrollment)
        db.commit()
        return enrollment.id


def post_karma(e, enrollment_id, key):
    """Envía al cliente HTTP el registro de karma del escenario."""
    return e.client.post(
        "/api/teacher/karma-transactions",
        headers=HEADERS,
        json={
            "enrollment_id": enrollment_id,
            "behavior_id": e.ids.positive,
            "observation": "Treball cooperatiu del grup",
            "idempotency_key": key,
        },
    )


def test_two_enrollments_are_independent_and_retries_are_safe(environment):
    """Los registros de dos matrículas son independientes y admiten reintentos."""
    e = environment
    second = add_second_enrollment(e)
    first_key, second_key = str(uuid4()), str(uuid4())

    first = post_karma(e, e.ids.enrollment, first_key)
    other = post_karma(e, second, second_key)
    assert first.status_code == 201, first.text
    assert other.status_code == 201, other.text
    assert first.json()["id"] != other.json()["id"]

    retry_first = post_karma(e, e.ids.enrollment, first_key)
    retry_other = post_karma(e, second, second_key)
    assert retry_first.status_code == retry_other.status_code == 200
    assert retry_first.json()["id"] == first.json()["id"]
    assert retry_other.json()["id"] == other.json()["id"]

    for enrollment_id in (e.ids.enrollment, second):
        summary = e.client.get(
            f"/api/teacher/enrollments/{enrollment_id}/karma-summary"
        )
        assert summary.status_code == 200, summary.text
        assert summary.json()["current_karma"] == 106
        assert summary.json()["valid_movements"] == 1

    with e.session() as db:
        assert db.scalar(select(func.count()).select_from(KarmaTransaction)) == 2
        assert db.scalar(
            select(func.count()).select_from(AuditLog).where(
                AuditLog.entity_type == "KarmaTransaction",
                AuditLog.action == "CREATE",
            )
        ) == 2


def test_unauthorized_enrollment_does_not_block_valid_ones(environment):
    """Una matrícula no autorizada no bloquea registros independientes válidos."""
    e = environment
    second = add_second_enrollment(e)

    forbidden = post_karma(e, e.ids.other_enrollment, str(uuid4()))
    allowed = post_karma(e, second, str(uuid4()))
    assert forbidden.status_code in (403, 404), forbidden.text
    assert allowed.status_code == 201, allowed.text

    with e.session() as db:
        assert db.scalar(select(func.count()).select_from(KarmaTransaction)) == 1


def test_same_key_cannot_be_reused_for_another_student(environment):
    """Una clave de idempotencia no puede reutilizarse para otro estudiante."""
    e = environment
    second = add_second_enrollment(e)
    shared_key = str(uuid4())

    first = post_karma(e, e.ids.enrollment, shared_key)
    assert first.status_code == 201, first.text
    second_response = post_karma(e, second, shared_key)
    assert second_response.status_code == 409, second_response.text

    with e.session() as db:
        assert db.scalar(select(func.count()).select_from(KarmaTransaction)) == 1
