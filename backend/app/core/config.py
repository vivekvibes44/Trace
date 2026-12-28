from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    app_env: Literal["development", "production"] = "development"
    app_origin: str = "http://localhost:5173"
    database_url: str = "sqlite:///trace.sqlite3"
    trace_error_log: Path = Path("logs/errors.log")
    session_idle_seconds: int = Field(default=1800, ge=1, le=3600)
    session_absolute_seconds: int = Field(default=28800, ge=1, le=86400)
    login_window_seconds: int = Field(default=900, ge=1, le=3600)
    login_account_limit: int = Field(default=5, ge=1, le=30)
    login_client_limit: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_configuration(self) -> Self:
        if self.session_idle_seconds > self.session_absolute_seconds:
            raise ValueError("Session idle limit must not exceed the absolute limit")
        origin = urlsplit(self.app_origin)
        if (
            origin.scheme not in {"http", "https"}
            or not origin.hostname
            or origin.username is not None
            or origin.path
            or self.app_origin != f"{origin.scheme}://{origin.netloc}"
        ):
            raise ValueError("APP_ORIGIN must be an HTTP(S) origin without a path")
        if self.secure_cookies and origin.scheme != "https":
            raise ValueError("Production requires an HTTPS APP_ORIGIN")
        try:
            database = make_url(self.database_url)
        except ArgumentError:
            raise ValueError("DATABASE_URL must name a local SQLite file") from None
        if (
            database.drivername not in {"sqlite", "sqlite+pysqlite"}
            or not database.database
            or database.database == ":memory:"
            or database.query
            or database.host is not None
            or database.username is not None
        ):
            raise ValueError("DATABASE_URL must name a local SQLite file")
        return self

    @property
    def secure_cookies(self) -> bool:
        return self.app_env == "production"

    @property
    def allowed_hosts(self) -> list[str]:
        host = urlsplit(self.app_origin).hostname
        assert host is not None
        if self.secure_cookies:
            return [host]
        return [host, "localhost", "127.0.0.1"]
