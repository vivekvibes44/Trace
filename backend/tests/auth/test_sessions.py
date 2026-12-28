from hashlib import sha256

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.sessions import COOKIE_NAME
from app.core.config import Settings
from app.main import create_app
from app.models.user import UserSession


def test_cookie_persistence_and_logout_revocation(app, client, admin, sign_in, mutation_headers):
    login = sign_in(client, admin)
    cookie = login.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie and "path=/" in cookie
    assert "domain=" not in cookie and "secure" not in cookie
    token = client.cookies.get(COOKIE_NAME)
    assert token not in login.text
    with Session(app.state.engine) as db:
        record = db.scalars(select(UserSession)).one()
        assert record.token_digest == sha256(token.encode("ascii")).hexdigest()
        assert record.csrf_token == login.json()["csrf_token"]
        assert record.created_at.utcoffset().total_seconds() == 0
    me = client.get("/api/auth/me")
    assert me.status_code == 200 and me.json()["user"] == login.json()["user"]
    logout = client.post("/api/auth/logout", headers=mutation_headers(me.json()))
    assert logout.status_code == 204 and "Max-Age=0" in logout.headers["set-cookie"]
    assert client.get("/api/auth/me").status_code == 401
    client.cookies.set(COOKIE_NAME, token)
    assert client.get("/api/auth/me").status_code == 401
    with Session(app.state.engine) as db:
        assert db.scalars(select(UserSession)).one().revoked_at is not None


def test_idle_boundary_and_activity_renewal(client, admin, clock, sign_in):
    sign_in(client, admin)
    clock.advance(9)
    assert client.get("/api/auth/me").status_code == 200
    clock.advance(10)
    assert client.get("/api/auth/me").status_code == 401


def test_absolute_boundary_even_with_activity(client, admin, clock, sign_in):
    sign_in(client, admin)
    for step in (9, 9, 9, 2):
        clock.advance(step)
        assert client.get("/api/auth/me").status_code == 200
    clock.advance(1)
    assert client.get("/api/auth/me").status_code == 401


def test_production_transport(settings, admin, app, clock, sign_in):
    production = Settings(
        _env_file=None, database_url=settings.database_url,
        app_env="production", app_origin="https://localhost",
    )
    secure_app = create_app(production, clock=clock)
    with TestClient(secure_app, base_url="https://localhost") as client:
        response = sign_in(client, admin, origin="https://localhost")
        cookie = response.headers["set-cookie"].lower()
        assert "; secure" in cookie and "httponly" in cookie and "samesite=strict" in cookie
        assert client.get("/api/auth/me").status_code == 200
        assert client.get("http://localhost/api/auth/me").status_code == 401
    app.state.engine.dispose()


def test_login_rotates_existing_session_when_csrf_is_valid(client, admin, sign_in, mutation_headers):
    login = sign_in(client, admin)
    old_token = client.cookies.get(COOKIE_NAME)
    denied = client.post("/api/auth/login", json=admin, headers={"Origin": "http://localhost:5173"})
    assert denied.status_code == 403
    rotated = client.post("/api/auth/login", json=admin, headers=mutation_headers(login.json()))
    assert rotated.status_code == 200 and old_token != client.cookies.get(COOKIE_NAME)
    assert rotated.json()["csrf_token"] != login.json()["csrf_token"]
    client.cookies.clear()
    client.cookies.set(COOKIE_NAME, old_token)
    assert client.get("/api/auth/me").status_code == 401
