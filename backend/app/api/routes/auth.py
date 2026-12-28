from datetime import datetime
from math import ceil

from fastapi import APIRouter, Request, Response
from sqlalchemy import select

from app.api.dependencies import DbSession, deny, record_audit, request_time, settings_for
from app.auth.dependencies import CurrentSession, require_csrf, require_origin
from app.auth.passwords import decoy_hash, verify_password
from app.auth.sessions import COOKIE_NAME, active_session, create_session, session_deadline
from app.core.config import Settings
from app.models.user import User, UserSession
from app.schemas.auth import LoginRequest, SessionRead
from app.schemas.users import normalize_username
from app.services.login_throttle import login_keys, retry_after

router = APIRouter(prefix="/auth")
COOKIE_OPTIONS = {"httponly": True, "samesite": "strict", "path": "/"}


def session_response(user: User, session: UserSession, now: datetime, settings: Settings) -> SessionRead:
    deadline = session_deadline(session, settings)
    return SessionRead(
        user=user, csrf_token=session.csrf_token, expires_at=deadline,
        expires_in_seconds=max(0, ceil((deadline - now).total_seconds())),
    )


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: DbSession) -> SessionRead:
    require_origin(request, db, action="auth.login.origin")
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "application/json":
        deny(db, request, 415, "JSON required", action="auth.login.content_type")

    settings = settings_for(request)
    now = request_time(request)
    previous = active_session(db, request.cookies.get(COOKIE_NAME), now, settings)
    if previous is not None:
        require_csrf(request, db, previous)

    username = normalize_username(payload.username)
    keys = login_keys(username, request.client.host if request.client else "unknown")
    wait = retry_after(db, keys, now, settings)
    if wait:
        deny(
            db, request, 429, "Too many login attempts",
            action="auth.login", outcome="blocked", headers={"Retry-After": str(wait)}, **keys,
        )

    user = db.scalar(select(User).where(User.username == username))
    password_hash = user.password_hash if user is not None else decoy_hash()
    matches = verify_password(payload.password.get_secret_value(), password_hash)
    if user is None or not matches or not user.is_active:
        deny(db, request, 401, "Invalid credentials", action="auth.login", outcome="failure", **keys)

    now = request_time(request)
    if previous is not None:
        previous.revoked_at = now
    token, session = create_session(db, user, now, settings)
    record_audit(db, request, "auth.login", "success", actor_id=user.id)
    response.set_cookie(
        COOKIE_NAME, token, max_age=settings.session_absolute_seconds,
        secure=settings.secure_cookies, **COOKIE_OPTIONS,
    )
    return session_response(user, session, now, settings)


@router.get("/me")
def me(request: Request, session: CurrentSession) -> SessionRead:
    return session_response(session.user, session, request_time(request), settings_for(request))


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: DbSession, session: CurrentSession) -> None:
    session.revoked_at = request_time(request)
    record_audit(db, request, "auth.logout", "success", actor_id=session.user_id)
    response.delete_cookie(COOKIE_NAME, secure=settings_for(request).secure_cookies, **COOKIE_OPTIONS)
