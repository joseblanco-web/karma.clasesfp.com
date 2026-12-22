"""Verifica métricas y permisos usando únicamente una base SQLite temporal."""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.auth import router as auth_router
from app.api.dependencies import get_db
from app.db.base import Base
from app.main import app
from app.models import User
from app.security.passwords import hash_password
from app.services import system_metrics


def test_metrics_permissions_and_no_cookie_refresh(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'metrics.db'}")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    password = "Password-temporal-2026!"
    with session_factory.begin() as db:
        for role in ("ADMINISTRATOR", "TEACHER"):
            db.add(User(
                email=f"{role.lower()}@example.org",
                first_name="Prueba", last_name="Métricas", role=role,
                password_hash=hash_password(password), is_active=True,
                must_change_password=False, session_version=1,
            ))

    def override_db():
        with session_factory() as db:
            yield db

    monkeypatch.setitem(app.dependency_overrides, get_db, override_db)
    monkeypatch.setenv("KARMA_RUNTIME_MODE", "development")
    monkeypatch.delenv("KARMA_SERVE_FRONTEND", raising=False)
    endpoint = "/api/admin/system-settings/metrics"

    with TestClient(app) as client:
        for role, status in (("teacher", 403), ("administrator", 200)):
            client.cookies.clear()
            assert client.get(endpoint).status_code == 401
            login = client.post(
                auth_router.prefix + "/login",
                json={"email": f"{role}@example.org", "password": password},
                headers={"X-Karma-Request": "1"},
            )
            assert login.status_code == 200
            result = client.get(endpoint)
            assert result.status_code == status
            assert "set-cookie" not in result.headers
        assert result.headers["cache-control"] == "no-store"
        assert result.json()["deployment"] == "development"
        assert result.json()["environment"] in {"linux", "wsl"}
    engine.dispose()


def test_proc_aggregates_and_runtime_profiles(tmp_path, monkeypatch):
    monkeypatch.setattr(system_metrics, "PROC", tmp_path)
    monkeypatch.setattr(system_metrics, "_cpu_sample", None)
    monkeypatch.setattr(system_metrics, "_cpu_percent", None)
    (tmp_path / "net").mkdir()
    (tmp_path / "net/tcp").write_text("header\n0: hidden hidden 0A\n1: hidden hidden 01\n")
    (tmp_path / "meminfo").write_text("MemTotal: 1024 kB\nMemAvailable: 256 kB\n")
    (tmp_path / "stat").write_text("cpu 10 0 0 10 0 0 0 0 0 0\n")
    monkeypatch.setattr(system_metrics, "monotonic", lambda: 10)
    monkeypatch.setenv("KARMA_RUNTIME_MODE", "caddy")
    monkeypatch.delenv("KARMA_SERVE_FRONTEND", raising=False)
    sample = system_metrics.collect_system_metrics()
    assert sample.deployment == "caddy"
    assert sample.cpu_percent is None
    assert sample.memory.available_bytes == 256 * 1024
    assert sample.tcp.model_dump() == {
        "listening": 1, "established": 1, "other": 0, "includes_ipv6": False,
    }
    (tmp_path / "stat").write_text("cpu 20 0 0 20 0 0 0 0 0 0\n")
    monkeypatch.setattr(system_metrics, "monotonic", lambda: 15)
    monkeypatch.setenv("KARMA_SERVE_FRONTEND", "1")
    sample = system_metrics.collect_system_metrics()
    assert sample.deployment == "evaluation"
    assert sample.cpu_percent == 50
