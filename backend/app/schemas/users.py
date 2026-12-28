from datetime import datetime
from re import compile

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

from app.auth.roles import UserRole

USERNAME_FORMAT = compile(r"[a-z0-9][a-z0-9_.-]{2,49}")


def normalize_username(username: str) -> str:
    return username.strip().lower()


class CreateUser(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    username: str = Field(max_length=50)
    password: SecretStr = Field(min_length=12, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        username = normalize_username(value)
        if not USERNAME_FORMAT.fullmatch(username):
            raise ValueError("Invalid username")
        return username


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: UserRole
    created_at: datetime
