from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import cli
from app.auth.passwords import hash_password, verify_password
from app.auth.roles import UserRole
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.users import CreateUser
from app.services.auth_bootstrap import AdministratorExistsError, create_admin

PASSWORD = "synthetic-bootstrap-password"


def test_hashes_are_salted_argon2id_and_verify():
    first = hash_password(PASSWORD)
    second = hash_password(PASSWORD)
    assert first.startswith("$argon2id$") and first != second
    assert PASSWORD not in first and verify_password(PASSWORD, first)
    assert not verify_password("incorrect-password", first)
    assert not verify_password(PASSWORD, "invalid-hash")


def test_bootstrap_race_commits_one_admin_and_one_audit_entry(app):
    engine = app.state.engine
    with Session(engine) as db:
        assert db.scalars(select(User)).all() == []
    barrier = Barrier(2)

    def attempt(username):
        credentials = CreateUser(username=username, password=PASSWORD)
        barrier.wait(timeout=10)
        try:
            create_admin(engine, credentials)
            return username
        except AdministratorExistsError:
            return None

    with ThreadPoolExecutor(max_workers=2) as executor:
        outcomes = list(executor.map(attempt, ("first-admin", "other-admin")))
    winners = [username for username in outcomes if username is not None]
    assert len(winners) == 1
    with Session(engine) as db:
        user = db.scalars(select(User)).one()
        assert user.username == winners[0] and user.role == UserRole.ADMINISTRATOR
        assert user.password_hash != PASSWORD and verify_password(PASSWORD, user.password_hash)
        audit = db.scalars(select(AuditLog)).one()
        assert (audit.action, audit.outcome, audit.actor_id) == ("auth.bootstrap", "success", user.id)
    engine.dispose()


def test_cli_prompts_and_refuses_to_replace_existing_admin(app, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["app.cli", "create-admin", "--username", "cli-admin"])
    prompts = []

    def password_prompt(prompt):
        prompts.append(prompt)
        return PASSWORD

    monkeypatch.setattr(cli, "getpass", password_prompt)
    cli.main()
    assert prompts == ["Password: ", "Confirm password: "]
    assert capsys.readouterr().out == "Administrator created.\n"
    monkeypatch.setattr("sys.argv", ["app.cli", "create-admin", "--username", "other-admin"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 1 and "already exists" in capsys.readouterr().err
    with Session(app.state.engine) as db:
        assert db.scalars(select(User.username)).all() == ["cli-admin"]
    app.state.engine.dispose()
