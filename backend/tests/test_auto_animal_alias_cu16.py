"""Pruebas de elección de un alias disponible dentro del grupo al matricular al estudiante.

RF40: generación automática de alias por grupo.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | Anexo IV | CU16, RF40, BR15"""
import re
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

import app.models
from app.db.base import Base
from app.models import Enrollment, Group, Student, User, SystemSettings
from app.schemas.enrollment import EnrollmentCreate
from app.services import enrollment_service
from app.services.animal_alias_service import ANIMAL_ALIASES, next_animal_alias
from app.security.passwords import hash_password


@pytest.fixture
def seeded(tmp_path, monkeypatch):
    """Prepara el escenario de elección de un alias disponible dentro del grupo al matricular al estudiante."""
    engine = create_engine(f"sqlite:///{tmp_path / 'aliases.db'}")
    @event.listens_for(engine, "connect")
    def fk(conn, _):
        """Activa claves foráneas en la conexión de prueba."""
        conn.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(enrollment_service, "SessionLocal", Session)
    with Session() as db:
        admin = User(email="admin@example.com",password_hash=hash_password("TestPassword1234!"),
                     role="ADMINISTRATOR",first_name="Admin",last_name="Test",
                     is_active=True,must_change_password=False,session_version=1)
        group = Group(name="A", academic_year="2026-2027")
        other = Group(name="B", academic_year="2026-2027")
        settings = SystemSettings(id=1,current_academic_year="2026-2027",
                                  initial_karma=50,ranking_mode="DISABLED")
        db.add_all([admin,group,other,settings])
        db.flush()
        students = [Student(first_name=f"Alumno{i}",last_name="Test") for i in range(20)]
        db.add_all(students)
        db.commit()
        ids = (admin.id,group.id,other.id,[x.id for x in students])
    yield Session,*ids
    engine.dispose()


def test_aliases_generated_unique_per_group_and_suffix(seeded):
    """El generador evita duplicados en el grupo y añade un sufijo si se agotan los nombres."""
    Session, admin_id, group_id, other_id, students = seeded
    assert len(ANIMAL_ALIASES) == 18
    assert len(set(x.casefold() for x in ANIMAL_ALIASES)) == 18
    assert all(re.fullmatch(r"[A-Za-z0-9]{3,20}", x) for x in ANIMAL_ALIASES)
    assigned = [
        enrollment_service.create_enrollment(
            EnrollmentCreate(student_id=sid,group_id=group_id),
            administrator_id=admin_id,
        ).alias
        for sid in students[:19]
    ]
    assert assigned[:18] == list(ANIMAL_ALIASES)
    assert assigned[18] == ANIMAL_ALIASES[0] + "2"
    assert len({x.casefold() for x in assigned}) == 19
    assert enrollment_service.create_enrollment(
        EnrollmentCreate(student_id=students[19],group_id=other_id),
        administrator_id=admin_id,
    ).alias == ANIMAL_ALIASES[0]


def test_manual_alias_backward_compatible(seeded):
    """El alta sigue admitiendo un alias manual."""
    Session, admin_id, group_id, other_id, students = seeded
    entry = enrollment_service.create_enrollment(
        EnrollmentCreate(student_id=students[0],group_id=group_id,alias="AnimalLibre"),
        administrator_id=admin_id,
    )
    assert entry.alias == "AnimalLibre"
    with Session() as db:
        assert next_animal_alias(db, group_id) == ANIMAL_ALIASES[0]
