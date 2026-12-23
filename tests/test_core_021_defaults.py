from fastapi.testclient import TestClient

from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings


def test_default_internal_routes_absent(monkeypatch):
    monkeypatch.setenv("ENG01_CORE_SESSIONS", "false")
    monkeypatch.setenv("ENG01_AGENT_VERIFICATION", "false")
    assert Settings.model_fields["core_sessions"].default is False
    app = create_application()
    assert all(not r.path.startswith("/internal/v1/core") for r in app.routes)
    assert TestClient(app).get("/internal/v1/core/cases/other/session").status_code == 404


def test_opt_in_registers_routes_without_connecting_database(monkeypatch):
    monkeypatch.setenv("ENG01_CORE_SESSIONS", "true")
    monkeypatch.setenv("ENG01_AGENT_VERIFICATION", "false")
    monkeypatch.delenv("ENG01_DB_PASSWORD", raising=False)
    app = create_application()
    assert any(r.path == "/internal/v1/core/cases/{request_id}/session" for r in app.routes)
    assert TestClient(app).get("/internal/v1/core/cases/other/session").status_code == 401
