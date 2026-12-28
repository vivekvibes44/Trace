from collections.abc import Iterator
from datetime import datetime
from typing import Annotated, NoReturn

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.audit import AuditLog


def get_db(request: Request) -> Iterator[Session]:
    # P1-01 auth requests update session state or audit records. Reserve the
    # SQLite writer before reading authorization/throttle state.
    with Session(request.app.state.engine.execution_options(sqlite_immediate=True)) as db:
        db.connection()
        yield db
        db.commit()


DbSession = Annotated[Session, Depends(get_db, scope="function")]


def settings_for(request: Request) -> Settings:
    return request.app.state.settings


def request_time(request: Request) -> datetime:
    return request.app.state.clock()


def record_audit(
    db: Session, request: Request, action: str, outcome: str,
    *, actor_id: int | None = None, target_user_id: int | None = None,
    account_key: str | None = None, client_key: str | None = None,
) -> None:
    db.add(AuditLog(
        occurred_at=request_time(request),
        request_id=request.state.request_id,
        action=action,
        outcome=outcome,
        actor_id=actor_id,
        target_user_id=target_user_id,
        account_key=account_key,
        client_key=client_key,
    ))


def deny(
    db: Session, request: Request, status: int, detail: str,
    *, action: str = "auth.access", outcome: str = "denied",
    actor_id: int | None = None, headers: dict[str, str] | None = None,
    account_key: str | None = None, client_key: str | None = None,
) -> NoReturn:
    # Denials are recorded before any business mutation. Keep their audit
    # record even though the dependency unwinds the request on HTTPException.
    record_audit(
        db, request, action, outcome, actor_id=actor_id,
        account_key=account_key, client_key=client_key,
    )
    db.commit()
    raise HTTPException(status, detail, headers=headers)
