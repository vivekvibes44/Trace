from enum import StrEnum

from sqlalchemy import Enum


class UserRole(StrEnum):
    ADMINISTRATOR = "administrator"
    ANALYST = "analyst"


role_type = Enum(
    UserRole, name="user_role", native_enum=False, create_constraint=True,
    values_callable=lambda roles: [role.value for role in roles],
)
