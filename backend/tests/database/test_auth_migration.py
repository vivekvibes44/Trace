from alembic import command
from alembic.config import Config
from pathlib import Path

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database.session import make_engine


def test_empty_database_migration_and_constraints(disposable_database):
    settings, path = disposable_database
    assert not path.exists()
    config = Config(Path(__file__).resolve().parents[2] / "alembic.ini")
    command.upgrade(config, "0001_auth_foundation")
    command.check(config)
    engine = make_engine(settings.database_url)
    try:
        assert set(inspect(engine).get_table_names()) == {
            "alembic_version", "users", "user_sessions", "audit_logs",
        }
        with engine.connect() as connection:
            assert connection.execute(text("PRAGMA foreign_keys")).scalar_one() == 1
            assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == (
                "0001_auth_foundation"
            )
            assert connection.execute(text("SELECT count(*) FROM users")).scalar_one() == 0

        with engine.begin() as connection:
            connection.execute(text(
                "INSERT INTO users (username, password_hash, role, created_at) "
                "VALUES ('fixture-user', 'sentinel', 'analyst', '2026-01-01')"
            ))
        invalid_inserts = [
            "INSERT INTO users (username, password_hash, role, created_at) "
            "VALUES ('fixture-user', 'sentinel', 'analyst', '2026-01-01')",
            "INSERT INTO users (username, password_hash, role, created_at) "
            "VALUES ('uppercase-USER', 'sentinel', 'analyst', '2026-01-01')",
            "INSERT INTO users (username, password_hash, role, created_at) "
            "VALUES ('bad-role', 'sentinel', 'other', '2026-01-01')",
            "INSERT INTO audit_logs (occurred_at, action, outcome, actor_id) "
            "VALUES ('2026-01-01', 'auth.access', 'denied', 999)",
            "INSERT INTO user_sessions "
            "(token_digest, user_id, csrf_token, created_at, last_seen_at, expires_at) "
            "VALUES ('session', 999, 'csrf', '2026-01-01', '2026-01-01', '2026-01-02')",
            "INSERT INTO user_sessions "
            "(token_digest, user_id, csrf_token, created_at, last_seen_at, expires_at) "
            "VALUES ('session', 1, 'csrf', '2026-01-02', '2026-01-02', '2026-01-01')",
        ]
        for statement in invalid_inserts:
            with pytest.raises(IntegrityError), engine.begin() as connection:
                connection.execute(text(statement))
    finally:
        engine.dispose()
