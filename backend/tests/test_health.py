import json
from datetime import datetime


def test_public_health_and_no_public_schema(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["cache-control"] == "no-store"
    assert len(response.headers["x-request-id"]) == 32
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_unhandled_error_writes_redacted_file_record(app, client, settings):
    @app.get("/test-error/{identifier}")
    def fail(identifier: str):
        raise RuntimeError("private exception text")

    assert client.get("/api/health").status_code == 200
    response = client.get("/test-error/private-identifier?token=private-query")
    assert response.status_code == 500

    contents = settings.trace_error_log.read_text(encoding="utf-8")
    record, = [json.loads(line) for line in contents.splitlines()]
    assert record["request_id"] == response.headers["X-Request-ID"]
    assert record["error_type"] == "RuntimeError"
    assert record["status_code"] == 500
    assert record["route"] == "/test-error/{identifier}"
    assert datetime.fromisoformat(record["timestamp"]).utcoffset().total_seconds() == 0
    assert "private-" not in contents and "private exception text" not in contents
