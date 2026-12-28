from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.main import create_app
from app.schemas.users import CreateUser
from app.services.auth_bootstrap import create_admin

ORIGIN = "http://localhost:5173"
ADMIN_USERNAME = "trace-admin"
TEST_PASSWORD = "synthetic-fixture-password"


@dataclass
class Clock:
    now: datetime = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self):
        return self.now

    def advance(self, seconds: int) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture
def disposable_database(tmp_path, monkeypatch):
    path = tmp_path / "trace-test.sqlite3"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path.as_posix()}")
    monkeypatch.setenv("TRACE_ERROR_LOG", str(tmp_path / "logs" / "errors.log"))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("APP_ORIGIN", ORIGIN)
    settings = Settings(
        _env_file=None, app_env="development", app_origin=ORIGIN,
        session_idle_seconds=10, session_absolute_seconds=30,
        login_window_seconds=60, login_account_limit=3, login_client_limit=5,
    )
    database = make_url(settings.database_url).database
    assert database is not None
    resolved = Path(database).resolve()
    assert resolved == path.resolve() and resolved.is_relative_to(tmp_path.resolve())
    assert not resolved.exists()
    return settings, path


@pytest.fixture
def settings(disposable_database):
    settings, _ = disposable_database
    config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
    command.upgrade(config, "0001_auth_foundation")
    return settings


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def app(settings, clock):
    return create_app(settings, clock=clock)


@pytest.fixture
def client(app):
    with TestClient(app, base_url="http://localhost") as client:
        yield client


@pytest.fixture
def admin(app):
    create_admin(
        app.state.engine, CreateUser(username=ADMIN_USERNAME, password=TEST_PASSWORD),
    )
    return {"username": ADMIN_USERNAME, "password": TEST_PASSWORD}


@pytest.fixture
def sign_in():
    def login(client, credentials, *, origin=ORIGIN):
        result = client.post("/api/auth/login", json=credentials, headers={"Origin": origin})
        assert result.status_code == 200, result.text
        return result
    return login


@pytest.fixture
def mutation_headers():
    def headers(session, *, origin=ORIGIN):
        return {"Origin": origin, "X-CSRF-Token": session["csrf_token"]}
    return headers
