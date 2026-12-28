from functools import lru_cache
from secrets import token_urlsafe

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password, password_hash)
    except (UnknownHashError, ValueError):
        return False


@lru_cache(maxsize=1)
def decoy_hash() -> str:
    """Use the same work factor when the supplied identity does not exist."""
    return hash_password(token_urlsafe(32))
