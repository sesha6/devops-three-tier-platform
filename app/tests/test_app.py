from app import app as app_module


def test_liveness_endpoint():
    client = app_module.app.test_client()
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_readiness_endpoint_when_database_is_available(monkeypatch):
    monkeypatch.setattr(app_module, "database_ready", lambda: True)
    response = app_module.app.test_client().get("/readyz")
    assert response.status_code == 200
    assert response.get_json()["dependency"] == "postgresql"


def test_readiness_endpoint_when_database_is_unavailable(monkeypatch):
    monkeypatch.setattr(app_module, "database_ready", lambda: False)
    response = app_module.app.test_client().get("/readyz")
    assert response.status_code == 503


def test_create_task_rejects_empty_title():
    response = app_module.app.test_client().post("/api/tasks", json={"title": "  "})
    assert response.status_code == 400
    assert "title is required" in response.get_json()["error"]


def test_create_task_rejects_long_title():
    response = app_module.app.test_client().post("/api/tasks", json={"title": "x" * 201})
    assert response.status_code == 400


def test_create_task_returns_created_task(monkeypatch):
    expected = {"id": 7, "title": "Practise Docker", "completed": False}
    monkeypatch.setattr(app_module, "create_task", lambda title: expected)
    response = app_module.app.test_client().post(
        "/api/tasks", json={"title": "Practise Docker"}
    )
    assert response.status_code == 201
    assert response.get_json() == expected


def test_metrics_endpoint_is_available():
    response = app_module.app.test_client().get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data or b"python_info" in response.data
