"""Pruebas de previsualización y restauración controlada de una instantánea, con invalidación de sesiones.

Pruebas de restauración: solo usan archivos SQLite de tmp_path.

Ref: TFG_JOSE_BLANCO-pec2-v4.pdf | Sec. 2.8, 2.9 | RNF19"""
import json
from contextlib import closing
from pathlib import Path
import sqlite3
from time import time

import pytest

# Reutilizamos las migraciones de producción del paso 24.1.
from tests.test_backup_database import production_schema  # noqa: F401
from app.scripts.backup_database import create_backup, verify_database
from app.scripts.restore_database import (
    RestoreError,
    preview_restore,
    restore_database,
    main,
)


@pytest.fixture
def scenario(production_schema, tmp_path):
    """Prepara el escenario de previsualización y restauración controlada de una instantánea, con invalidación de sesiones."""
    live = production_schema
    now = int(time())
    with closing(sqlite3.connect(live)) as db:
        db.execute(
            'INSERT INTO "user" '
            '(email, password_hash, role, first_name, last_name, session_version) '
            "VALUES ('historico@test.example', 'hash', 'TEACHER', 'Ana', 'Prueba', 2)"
        )
        uid = db.execute(
            "SELECT id FROM user WHERE email = 'historico@test.example'"
        ).fetchone()[0]
        db.execute(
            "INSERT INTO user_session "
            "(user_id, token_hash, created_at, expires_at, revoked_at) "
            "VALUES (?, ?, ?, ?, NULL)",
            (uid, "a" * 64, now - 30, now + 3600),
        )
        db.commit()
    backup, info = create_backup(live, tmp_path / "old-backups")
    with closing(sqlite3.connect(live)) as db:
        db.execute(
            'UPDATE "user" SET email = ? WHERE id = ?',
            ("actual@test.example", uid),
        )
        db.execute('UPDATE "user" SET session_version = 4 WHERE id = ?', (uid,))
        db.commit()
    return live, backup, info["sha256"], uid, tmp_path / "rescue"


def test_preview_does_not_change_database(scenario):
    """La vista previa conserva la base de destino."""
    live, backup, sha, uid, rescue_dir = scenario
    before = verify_database(live)["sha256"]
    preview = preview_restore(backup, live)
    assert preview.source_sha256 == sha
    assert preview.target_sha256 == before
    assert main(["--from-backup", str(backup), "--database", str(live)]) == 0
    assert verify_database(live)["sha256"] == before
    assert not rescue_dir.exists()


def test_real_restore_rescues_old_data_and_revokes_all_sessions(scenario):
    """La restauración conserva una copia de rescate y revoca las sesiones."""
    live, backup, sha, uid, rescue_dir = scenario
    result = restore_database(backup, live, rescue_dir, confirm_sha256=sha)
    assert result.rescue_path.is_file()
    assert result.revoked_sessions == 1
    assert result.rotated_users == 1
    assert verify_database(live)["alembic"] == "c41e1b2a93d7"
    assert result.rescue_path.stat().st_mode & 0o777 == 0o600

    with closing(sqlite3.connect(live)) as db:
        email, version = db.execute(
            'SELECT email, session_version FROM "user" WHERE id = ?', (uid,)
        ).fetchone()
        assert email == "historico@test.example"
        assert version == 3  # Versión del backup (2) + rotación forzosa (1)
        assert db.execute("SELECT revoked_at FROM user_session").fetchone()[0] is not None
        row = db.execute(
            "SELECT user_id, action, entity_type, new_values FROM audit_log "
            "WHERE action = 'RESTORE'"
        ).fetchone()
        assert row[0:3] == (None, "RESTORE", "SYSTEM")
        assert json.loads(row[3])["backup_sha256"] == sha
    with sqlite3.connect(result.rescue_path) as db:
        assert db.execute(
            'SELECT email FROM "user" WHERE id = ?', (uid,)
        ).fetchone()[0] == "actual@test.example"
        assert db.execute(
            'SELECT session_version FROM "user" WHERE id = ?', (uid,)
        ).fetchone()[0] == 4


def test_wrong_confirmation_or_corrupt_source_preserves_original(scenario, tmp_path):
    """Una confirmación errónea o una copia corrupta preservan el original."""
    live, backup, sha, uid, rescue_dir = scenario
    before = verify_database(live)["sha256"]
    with pytest.raises(RestoreError, match="Confirmación"):
        restore_database(backup, live, rescue_dir, confirm_sha256="0" * 64)
    assert verify_database(live)["sha256"] == before
    corrupt = tmp_path / "corrupt.db"
    corrupt.write_bytes(b"SQLite corrupto")
    with pytest.raises(RestoreError):
        restore_database(corrupt, live, rescue_dir, confirm_sha256="0" * 64)
    assert verify_database(live)["sha256"] == before
    assert not rescue_dir.exists()


def test_wal_sidecar_blocks_restore(scenario):
    """Los archivos auxiliares de WAL impiden restaurar encima de una base en uso."""
    live, backup, sha, uid, rescue_dir = scenario
    before = verify_database(live)["sha256"]
    sentinel = Path(str(live) + "-wal")
    sentinel.write_bytes(b"NO BORRAR A MANO EN PRODUCCION")
    try:
        with pytest.raises(RestoreError, match="-wal"):
            restore_database(backup, live, rescue_dir, confirm_sha256=sha)
    finally:
        sentinel.unlink()
    assert verify_database(live)["sha256"] == before
    assert not rescue_dir.exists()


def test_open_sqlite_connection_blocks_restore(scenario):
    """Nunca reemplazar el archivo si otro proceso mantiene una conexión abierta."""
    live, backup, sha, uid, rescue_dir = scenario
    before = verify_database(live)["sha256"]
    with closing(sqlite3.connect(live)) as conn:
        conn.execute("SELECT COUNT(*) FROM user").fetchone()
        with pytest.raises(RestoreError, match="abierta|Existe .*-(?:wal|shm)"):
            restore_database(backup, live, rescue_dir, confirm_sha256=sha)
    assert verify_database(live)["sha256"] == before
    assert not rescue_dir.exists()
