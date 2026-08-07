from __future__ import annotations

import os

from fastapi.testclient import TestClient


def test_app_arranca_y_expone_rutas_basicas(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-no-red")
    monkeypatch.setenv("CADCAM_MODE", "simulation")

    from axiscam_orchestrator.config import get_settings

    get_settings.cache_clear()
    from axiscam_orchestrator.main import create_app

    app = create_app()

    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}

        jobs = client.get("/jobs")
        assert jobs.status_code == 200
        assert jobs.json() == []

        missing = client.get("/jobs/job_no_existe")
        assert missing.status_code == 404

    get_settings.cache_clear()
    os.environ.pop("ANTHROPIC_API_KEY", None)
