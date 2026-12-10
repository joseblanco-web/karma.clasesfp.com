"""Pruebas de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado.

Pruebas de seguridad y persistencia de CU10.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU10, RF43, BR22, RNF05"""
import csv
from io import StringIO

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

import app.models
from app.db.base import Base
from app.models import AuditLog, Enrollment, Group, Student, TeachingAssignment, User
from app.security.passwords import hash_password, verify_password
from app.services import classroom_credentials_service as service


@pytest.fixture
def seeded(tmp_path, monkeypatch):
    """Prepara el escenario de emisión de credenciales temporales de aula y exportación del listado de un grupo autorizado."""
    engine = create_engine(f"sqlite:///{tmp_path / 'cu10.db'}")
    @event.listens_for(engine, "connect")
    def configure(connection, _):
        """Configura la conexión SQLite utilizada por el escenario."""
        connection.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(service, "SessionLocal", Session)
    with Session() as db:
        admin = User(email="admin@example.com", role="ADMINISTRATOR",
                     first_name="Admin", last_name="Test",
                     password_hash=hash_password("Original12345!"),
                     is_active=True, must_change_password=False, session_version=1)
        teacher = User(email="teacher@example.com", role="TEACHER",
                       first_name="Docent", last_name="Test",
                       password_hash=hash_password("Original12345!"),
                       is_active=True, must_change_password=False, session_version=1)
        student_user = User(email="student@example.com", role="STUDENT",
                            password_hash=hash_password("Original12345!"),
                            is_active=True, must_change_password=False, session_version=1)
        group = Group(name="A", academic_year="2026-2027")
        other_group = Group(name="B", academic_year="2026-2027")
        student = Student(first_name="Maria", last_name="Prova", user=student_user)
        db.add_all([admin, teacher, group, other_group, student])
        db.flush()
        db.add(Enrollment(student_id=student.id, group_id=group.id,
                          alias="AguilaReial", initial_karma=50, is_active=True))
        db.add(TeachingAssignment(teacher_user_id=teacher.id,
                                  group_id=group.id, is_active=True))
        db.commit()
        ids = admin.id, teacher.id, student_user.id, group.id, other_group.id
    yield Session, *ids
    engine.dispose()


def test_csv_rotates_secret_and_marks_change_required(seeded):
    """La exportación renueva el secreto y obliga a cambiar la contraseña."""
    Session, admin_id, teacher_id, student_id, group_id, _ = seeded
    result = service.generate_classroom_credentials(group_id, teacher_id)
    records = list(csv.DictReader(StringIO(result)))
    assert len(records) == 1
    record = records[0]
    assert record["Correo"] == "student@example.com"
    assert record["Alias"] == "AguilaReial"
    secret = record["Contraseña temporal"]
    assert len(secret) == 24
    with Session() as db:
        user = db.get(User, student_id)
        assert verify_password(secret, user.password_hash)
        assert not verify_password("Original12345!", user.password_hash)
        assert user.must_change_password is True
        assert user.session_version == 2
        audit = db.query(AuditLog).filter_by(entity_type="User", entity_id=student_id).one()
        assert secret not in str(audit.new_values)
        assert audit.new_values["credential_export_group_id"] == group_id


def test_teacher_cannot_export_unassigned_group(seeded):
    """Un docente no puede exportar credenciales de un grupo ajeno."""
    Session, admin_id, teacher_id, student_id, group_id, other_id = seeded
    with pytest.raises(service.ClassroomCredentialsForbidden):
        service.generate_classroom_credentials(other_id, teacher_id)
    with Session() as db:
        assert db.get(User, student_id).session_version == 1


def test_export_fails_without_valid_student_account_and_does_not_rotate(seeded):
    """Una cuenta de estudiante inválida impide la exportación y la rotación."""
    Session, admin_id, teacher_id, student_id, group_id, other_id = seeded
    with Session() as db:
        student = Student(first_name="Sense", last_name="Compte")
        db.add(student)
        db.flush()
        db.add(Enrollment(student_id=student.id, group_id=group_id,
                          alias="LlopIberic", initial_karma=50, is_active=True))
        db.commit()
    with pytest.raises(service.ClassroomCredentialsError):
        service.generate_classroom_credentials(group_id, admin_id)
    with Session() as db:
        assert db.get(User, student_id).session_version == 1
        assert db.query(AuditLog).count() == 0
