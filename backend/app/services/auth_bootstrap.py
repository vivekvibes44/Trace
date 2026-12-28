from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password
from app.auth.roles import UserRole
from app.database.types import utc_now
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.users import CreateUser


class AdministratorExistsError(Exception):
    pass


def create_admin(engine: Engine, credentials: CreateUser) -> None:
    password_hash = hash_password(credentials.password.get_secret_value())
    # Serialize the check and the insert across simultaneous CLI invocations.
    with Session(engine.execution_options(sqlite_immediate=True)) as db, db.begin():
        existing = db.scalar(select(User.id).where(User.role == UserRole.ADMINISTRATOR).limit(1))
        if existing is not None:
            raise AdministratorExistsError
        now = utc_now()
        admin = User(
            username=credentials.username,
            password_hash=password_hash,
            role=UserRole.ADMINISTRATOR,
            created_at=now,
        )
        db.add(admin)
        db.flush()
        db.add(AuditLog(
            occurred_at=now, action="auth.bootstrap", outcome="success",
            actor_id=admin.id, target_user_id=admin.id,
        ))
