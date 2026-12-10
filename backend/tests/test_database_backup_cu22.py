"""Pruebas de generación y descarga administrativa de una instantánea consistente con registro de auditoría.

CU22: instantánea coherente de SQLite y auditoría sin datos sensibles.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU22, RF46, BR23, RNF19"""
import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

import app.models
from app.db.base import Base
from app.models import AuditLog, User
from app.services import database_backup_service as service


def test_backup_integrity_and_audit(tmp_path, monkeypatch):
    """La copia conserva la integridad y su generación queda auditada."""
    db_path = tmp_path / "source.db"
    engine = create_engine(f"sqlite:///{db_path}")
    @event.listens_for(engine, "connect")
    def set_fk(conn, _):
        """Habilita las claves foráneas en la conexión SQLite de prueba."""
        conn.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(service, "DB_PATH", db_path)
    monkeypatch.setattr(service, "SessionLocal", Session)
    with Session() as db:
        actor = User(
            email="admin@example.com", role="ADMINISTRATOR",
            first_name="Prova", last_name="Admin", password_hash="secret-hash",
            is_active=True, must_change_password=False, session_version=1,
        )
        db.add(actor)
        db.commit()
        admin_id = actor.id

    path, temp = service.create_database_backup(admin_id)
    try:
        assert path.exists()
        with sqlite3.connect(path) as backup:
            assert backup.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            assert backup.execute("SELECT email FROM user").fetchone()[0] == "admin@example.com"
        with Session() as db:
            record = db.query(AuditLog).filter_by(action="BACKUP_SUCCESS").one()
            assert record.user_id == admin_id
            assert record.new_values["integrity_check"] == "ok"
    finally:
        temp.cleanup()
        engine.dispose()
    assert not path.exists()
