"""Pruebas de creación y verificación de una copia de SQLite desde la línea de comandos.

Pruebas de copias de seguridad con el esquema real (SQLite temporal).

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.4, 2.8, 2.9 | CU22, RF46, RNF19, BR23"""

import importlib.util
import sqlite3
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, event

from app.scripts.backup_database import (
    BackupVerificationError,
    create_backup,
    verify_database,
)


def _apply_migration(engine, revisions: Path, rev: str):
    """Ejecuta la revisión de Alembic sobre la conexión de prueba."""
    paths = list(revisions.glob(f"{rev}_*.py"))
    assert len(paths) == 1, f"Debe existir una migración {rev}"
    spec = importlib.util.spec_from_file_location(f"test_backup_{rev}", paths[0])
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with engine.begin() as conn:
        context = MigrationContext.configure(conn)
        with Operations.context(context):
            module.upgrade()


@pytest.fixture
def production_schema(tmp_path):
    """No toca karma_fpgb.db ni necesita levantar el servidor."""
    path = tmp_path / "source.db"
    engine = create_engine(f"sqlite:///{path}")

    @event.listens_for(engine, "connect")
    def _foreign_keys(connection, _):
        """Habilita las claves foráneas en la conexión SQLite de prueba."""
        connection.execute("PRAGMA foreign_keys=ON")

    versions = Path(__file__).resolve().parents[1] / "migrations" / "versions"
    for revision in ("2e82fc9e090f", "0ad20e0575ab", "c41e1b2a93d7"):
        _apply_migration(engine, versions, revision)

    with engine.begin() as conn:
        # Las migraciones invocadas directamente no insertan alembic_version.
        conn.exec_driver_sql(
            "CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"
        )
        conn.exec_driver_sql(
            "INSERT INTO alembic_version (version_num) VALUES ('c41e1b2a93d7')"
        )
    engine.dispose()
    return path


def test_backup_uses_wal_and_preserves_records(production_schema, tmp_path):
    """La copia recoge los registros de una base con WAL activo."""
    with sqlite3.connect(production_schema) as conn:
        assert conn.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        conn.execute(
            'INSERT INTO "user" (email, password_hash, role, first_name, last_name) '
            "VALUES ('prof@test.example', 'test-hash', 'TEACHER', 'Prueba', 'Uno')"
        )
        conn.commit()
        # La conexión sigue abierta durante la copia, igual que un servidor.
        copied, info = create_backup(production_schema, tmp_path / "backups")

    assert copied.exists()
    assert info["integrity"] == "ok"
    assert info["triggers"] >= 27
    assert info["alembic"] == "c41e1b2a93d7"
    with sqlite3.connect(copied) as conn:
        assert conn.execute(
            'SELECT COUNT(*) FROM "user" WHERE email = ?',
            ('prof@test.example',),
        ).fetchone()[0] == 1
    assert (copied.stat().st_mode & 0o777) == 0o600


def test_corrupt_file_is_rejected(tmp_path):
    """Se rechaza un archivo corrupto."""
    bad = tmp_path / "broken.db"
    bad.write_bytes(b"Esto no es SQLite")
    with pytest.raises(BackupVerificationError):
        verify_database(bad)


def test_invalid_source_does_not_create_a_backup(tmp_path):
    """Un origen inválido no produce una copia."""
    source = tmp_path / "other.db"
    with sqlite3.connect(source) as conn:
        conn.execute("CREATE TABLE unexpected (id INTEGER)")
    target = tmp_path / "backups"
    with pytest.raises(BackupVerificationError):
        create_backup(source, target)
    assert not target.exists() or not list(target.iterdir())
