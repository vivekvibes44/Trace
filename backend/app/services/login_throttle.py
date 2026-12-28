from datetime import datetime, timedelta
from hashlib import sha256
from math import ceil

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.audit import AuditLog


def login_keys(username: str, client: str) -> dict[str, str]:
    # Keep untrusted credential fields and raw client addresses out of the audit log.
    return {
        "account_key": sha256(username.encode("utf-8")).hexdigest(),
        "client_key": sha256(client.encode("utf-8")).hexdigest(),
    }


def retry_after(db: Session, keys: dict[str, str], now: datetime, settings: Settings) -> int:
    """Check sliding windows for both the account and the connecting client."""
    window = timedelta(seconds=settings.login_window_seconds)
    retry_seconds = 0
    for column, key, limit in (
        (AuditLog.account_key, keys["account_key"], settings.login_account_limit),
        (AuditLog.client_key, keys["client_key"], settings.login_client_limit),
    ):
        cutoff = db.scalar(
            select(AuditLog.occurred_at)
            .where(
                AuditLog.action == "auth.login",
                AuditLog.outcome == "failure",
                column == key,
                AuditLog.occurred_at > now - window,
            )
            .order_by(AuditLog.occurred_at.desc())
            .offset(limit - 1)
            .limit(1)
        )
        if cutoff is not None:
            retry_seconds = max(retry_seconds, ceil((cutoff + window - now).total_seconds()))
    return retry_seconds
