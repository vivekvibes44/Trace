from datetime import datetime, timedelta
from hashlib import sha256
from re import compile
from secrets import token_urlsafe

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.user import User, UserSession

COOKIE_NAME = "trace_session"
TOKEN_FORMAT = compile(r"[A-Za-z0-9_-]{43}")


def create_session(
    db: Session, user: User, now: datetime, settings: Settings,
) -> tuple[str, UserSession]:
    token = token_urlsafe(32)
    session = UserSession(
        token_digest=sha256(token.encode("ascii")).hexdigest(),
        csrf_token=token_urlsafe(32),
        user_id=user.id,
        created_at=now,
        last_seen_at=now,
        expires_at=now + timedelta(seconds=settings.session_absolute_seconds),
    )
    db.add(session)
    return token, session


def session_deadline(session: UserSession, settings: Settings) -> datetime:
    idle_deadline = session.last_seen_at + timedelta(seconds=settings.session_idle_seconds)
    return min(idle_deadline, session.expires_at)


def active_session(
    db: Session, token: str | None, now: datetime, settings: Settings,
) -> UserSession | None:
    if token is None or not TOKEN_FORMAT.fullmatch(token):
        return None
    session = db.get(UserSession, sha256(token.encode("ascii")).hexdigest())
    if (
        session is None
        or session.revoked_at is not None
        or not session.user.is_active
        or now >= session_deadline(session, settings)
    ):
        return None
    return session


def revoke_user_sessions(db: Session, user_id: int, now: datetime) -> None:
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
