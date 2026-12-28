from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, Request

from app.api.dependencies import DbSession, deny, request_time, settings_for
from app.auth.roles import UserRole
from app.auth.sessions import COOKIE_NAME, TOKEN_FORMAT, active_session
from app.models.user import User, UserSession

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def require_origin(request: Request, db: DbSession, *, action: str = "auth.origin") -> None:
    if request.headers.getlist("origin") != [settings_for(request).app_origin]:
        deny(db, request, 403, "Request origin denied", action=action)


def require_csrf(request: Request, db: DbSession, session: UserSession) -> None:
    headers = request.headers.getlist("x-csrf-token")
    if (
        len(headers) != 1
        or not TOKEN_FORMAT.fullmatch(headers[0])
        or not compare_digest(headers[0], session.csrf_token)
    ):
        deny(db, request, 403, "CSRF validation failed", action="auth.csrf", actor_id=session.user_id)


def require_session(request: Request, db: DbSession) -> UserSession:
    now = request_time(request)
    session = active_session(db, request.cookies.get(COOKIE_NAME), now, settings_for(request))
    if session is None:
        deny(db, request, 401, "Authentication required")
    if request.method not in SAFE_METHODS:
        require_origin(request, db)
        require_csrf(request, db, session)
    session.last_seen_at = max(session.last_seen_at, now)
    return session


CurrentSession = Annotated[UserSession, Depends(require_session)]


def require_admin(request: Request, db: DbSession, session: CurrentSession) -> User:
    if session.user.role != UserRole.ADMINISTRATOR:
        deny(db, request, 403, "Access denied", action="auth.role", actor_id=session.user_id)
    return session.user


def require_owner_or_admin(
    request: Request, db: DbSession, session: CurrentSession, owner_id: int,
) -> None:
    if session.user_id != owner_id and session.user.role != UserRole.ADMINISTRATOR:
        deny(db, request, 403, "Access denied", action="auth.resource", actor_id=session.user_id)


Administrator = Annotated[User, Depends(require_admin)]
