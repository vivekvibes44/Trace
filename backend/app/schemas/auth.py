from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from app.schemas.users import UserRead


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    username: str = Field(max_length=50)
    password: SecretStr = Field(min_length=1, max_length=128)


class SessionRead(BaseModel):
    user: UserRead
    csrf_token: str
    expires_at: datetime
    expires_in_seconds: int
