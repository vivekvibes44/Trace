from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.user import User

ORIGIN = "http://localhost:5173"
ORIGIN_HEADER = {"Origin": ORIGIN}


@pytest.mark.parametrize(("method", "route"), [
    ("GET", "/api/auth/me"),
    ("POST", "/api/auth/logout"),
    ("POST", "/api/users"),
    ("GET", "/api/users/1"),
    ("POST", "/api/users/1/revoke-sessions"),
])
def test_protected_routes_require_authentication(client, method, route):
    assert client.request(method, route).status_code == 401


def test_generic_login_errors_and_secret_redaction(app, client, admin, caplog):
    sentinel = "synthetic-secret-sentinel"
    for username in ("missing-user", admin["username"]):
        response = client.post(
            "/api/auth/login", json={"username": username, "password": sentinel},
            headers={**ORIGIN_HEADER, "X-Request-ID": sentinel},
        )
        assert response.status_code == 401
        assert response.json() == {"detail": "Invalid credentials"}
        assert sentinel not in response.headers["x-request-id"]
    with Session(app.state.engine) as db, db.begin():
        user = db.scalars(select(User)).one()
        user.is_active = False
    disabled = client.post("/api/auth/login", json=admin, headers=ORIGIN_HEADER)
    assert disabled.status_code == 401 and disabled.json() == response.json()
    malformed = client.post(
        "/api/auth/login", json={"username": sentinel, "password": [sentinel]},
        headers=ORIGIN_HEADER,
    )
    assert malformed.status_code == 422 and sentinel not in malformed.text
    with Session(app.state.engine) as db:
        audit = db.scalars(select(AuditLog).where(AuditLog.outcome == "failure")).all()
        assert len(audit) == 3 and all(row.actor_id is None for row in audit)
        assert all(sentinel not in (row.request_id, row.account_key, row.client_key) for row in audit)
    assert sentinel not in caplog.text


def test_forbidden_origin_or_csrf_cannot_change_session(client, admin, sign_in, mutation_headers):
    assert client.post("/api/auth/login", json=admin).status_code == 403
    assert client.post(
        "/api/auth/login", json=admin, headers={"Origin": "http://localhost:5174"},
    ).status_code == 403
    session = sign_in(client, admin).json()
    allowed = mutation_headers(session)
    rejected = [
        {"X-CSRF-Token": session["csrf_token"]},
        {**allowed, "Origin": "null"},
        {**allowed, "Origin": "http://localhost:5174"},
        ORIGIN_HEADER,
        {**allowed, "X-CSRF-Token": "a" * 43},
    ]
    for headers in rejected:
        assert client.post("/api/auth/logout", headers=headers).status_code == 403
        assert client.get("/api/auth/me").status_code == 200
    assert client.post("/api/auth/logout", headers=allowed).status_code == 204


def test_account_throttle_charges_concurrent_failures_and_ends_at_window(
    app, client, admin, clock,
):
    barrier = Barrier(4)
    bad = {**admin, "password": "wrong-password"}

    def attempt(index):
        with TestClient(app, base_url="http://localhost", client=(f"127.0.0.{index + 2}", 41000)) as worker:
            barrier.wait(timeout=10)
            return worker.post("/api/auth/login", json=bad, headers=ORIGIN_HEADER)

    with ThreadPoolExecutor(max_workers=4) as executor:
        responses = list(executor.map(attempt, range(4)))
    assert sorted(response.status_code for response in responses) == [401, 401, 401, 429]
    blocked = client.post("/api/auth/login", json=admin, headers=ORIGIN_HEADER)
    assert blocked.status_code == 429 and blocked.headers["retry-after"] == "60"
    clock.advance(59)
    denied = client.post("/api/auth/login", json=admin, headers=ORIGIN_HEADER)
    assert denied.status_code == 429 and denied.headers["retry-after"] == "1"
    clock.advance(1)
    assert client.post("/api/auth/login", json=admin, headers=ORIGIN_HEADER).status_code == 200


def test_client_throttle_counts_multiple_account_names(client, admin):
    for number in range(5):
        response = client.post(
            "/api/auth/login", json={"username": f"missing-{number}", "password": "incorrect"},
            headers={**ORIGIN_HEADER, "X-Forwarded-For": f"127.0.0.{number + 2}"},
        )
        assert response.status_code == 401
    response = client.post("/api/auth/login", json=admin, headers=ORIGIN_HEADER)
    assert response.status_code == 429 and response.headers["retry-after"] == "60"
