from fastapi import APIRouter, Request
from sqlalchemy import select

from app.api.dependencies import DbSession, deny, record_audit, request_time
from app.auth.dependencies import Administrator, CurrentSession, require_owner_or_admin
from app.auth.passwords import hash_password
from app.auth.roles import UserRole
from app.auth.sessions import revoke_user_sessions
from app.models.user import User
from app.schemas.users import CreateUser, UserRead

router = APIRouter(prefix="/users")


@router.post("", response_model=UserRead, status_code=201)
def create_user(payload: CreateUser, request: Request, db: DbSession, admin: Administrator) -> User:
    if db.scalar(select(User.id).where(User.username == payload.username)) is not None:
        deny(db, request, 409, "Username already exists", action="users.create", actor_id=admin.id)
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password.get_secret_value()),
        role=UserRole.ANALYST,
        created_at=request_time(request),
    )
    db.add(user)
    db.flush()
    record_audit(db, request, "users.create", "success", actor_id=admin.id, target_user_id=user.id)
    return user


@router.get("/{user_id}", response_model=UserRead)
def read_user(user_id: int, request: Request, db: DbSession, session: CurrentSession) -> User:
    require_owner_or_admin(request, db, session, owner_id=user_id)
    user = db.get(User, user_id)
    if user is None:
        deny(db, request, 404, "User not found", action="users.read", actor_id=session.user_id)
    return user


@router.post("/{user_id}/revoke-sessions", status_code=204)
def revoke_sessions(user_id: int, request: Request, db: DbSession, admin: Administrator) -> None:
    if db.get(User, user_id) is None:
        deny(db, request, 404, "User not found", action="users.revoke_sessions", actor_id=admin.id)
    revoke_user_sessions(db, user_id, request_time(request))
    record_audit(
        db, request, "users.revoke_sessions", "success", actor_id=admin.id, target_user_id=user_id,
    )
