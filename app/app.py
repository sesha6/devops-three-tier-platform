"""Small Flask API used to practise the DevOps delivery workflow."""

from __future__ import annotations

import os
from time import perf_counter
from typing import Any

import psycopg
from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from psycopg.rows import dict_row

app = Flask(__name__)

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests handled by the task tracker API",
    ("method", "endpoint", "status"),
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ("method", "endpoint"),
)


def get_connection() -> psycopg.Connection:
    """Open a PostgreSQL connection using the URL supplied by the environment."""
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://appuser:local-dev-password@localhost:5432/appdb",
    )
    return psycopg.connect(database_url, row_factory=dict_row, connect_timeout=3)


def database_ready() -> bool:
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")
        return True
    except psycopg.Error:
        return False


def serialise_task(task: dict[str, Any]) -> dict[str, Any]:
    result = dict(task)
    created_at = result.get("created_at")
    if created_at is not None and hasattr(created_at, "isoformat"):
        result["created_at"] = created_at.isoformat()
    return result


def list_tasks() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, completed, created_at FROM tasks ORDER BY id DESC"
        ).fetchall()
    return [serialise_task(row) for row in rows]


def create_task(title: str) -> dict[str, Any]:
    with get_connection() as connection:
        row = connection.execute(
            "INSERT INTO tasks (title) VALUES (%s) "
            "RETURNING id, title, completed, created_at",
            (title,),
        ).fetchone()
    return serialise_task(row)


def update_task(task_id: int, completed: bool) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            "UPDATE tasks SET completed = %s WHERE id = %s "
            "RETURNING id, title, completed, created_at",
            (completed, task_id),
        ).fetchone()
    return serialise_task(row) if row else None


def delete_task(task_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        return cursor.rowcount > 0


@app.before_request
def start_timer() -> None:
    g.request_started_at = perf_counter()


@app.after_request
def record_request_metrics(response: Response) -> Response:
    if request.endpoint != "metrics":
        endpoint = request.endpoint or "unmatched"
        REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
        elapsed = perf_counter() - getattr(g, "request_started_at", perf_counter())
        REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
    return response


@app.get("/healthz")
def healthz() -> Response:
    """Liveness check: confirms the Python process is responding."""
    return jsonify(status="ok", service="task-tracker-api")


@app.get("/readyz")
def readyz() -> tuple[Response, int] | Response:
    """Readiness check: confirms the API can reach PostgreSQL."""
    if not database_ready():
        return jsonify(status="not-ready", dependency="postgresql"), 503
    return jsonify(status="ready", dependency="postgresql")


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/api/tasks")
def get_tasks() -> tuple[Response, int] | Response:
    try:
        return jsonify(list_tasks())
    except psycopg.Error:
        app.logger.exception("Unable to read tasks from PostgreSQL")
        return jsonify(error="database temporarily unavailable"), 503


@app.post("/api/tasks")
def post_task() -> tuple[Response, int] | Response:
    payload = request.get_json(silent=True) or {}
    title = payload.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify(error="title is required and must be a non-empty string"), 400
    if len(title.strip()) > 200:
        return jsonify(error="title must be 200 characters or fewer"), 400
    try:
        return jsonify(create_task(title.strip())), 201
    except psycopg.Error:
        app.logger.exception("Unable to create task in PostgreSQL")
        return jsonify(error="database temporarily unavailable"), 503


@app.patch("/api/tasks/<int:task_id>")
def patch_task(task_id: int) -> tuple[Response, int] | Response:
    payload = request.get_json(silent=True) or {}
    completed = payload.get("completed")
    if not isinstance(completed, bool):
        return jsonify(error="completed must be true or false"), 400
    try:
        task = update_task(task_id, completed)
        if task is None:
            return jsonify(error="task not found"), 404
        return jsonify(task)
    except psycopg.Error:
        app.logger.exception("Unable to update task in PostgreSQL")
        return jsonify(error="database temporarily unavailable"), 503


@app.delete("/api/tasks/<int:task_id>")
def remove_task(task_id: int) -> tuple[Response, int] | Response:
    try:
        if not delete_task(task_id):
            return jsonify(error="task not found"), 404
        return jsonify(status="deleted"), 200
    except psycopg.Error:
        app.logger.exception("Unable to delete task from PostgreSQL")
        return jsonify(error="database temporarily unavailable"), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
