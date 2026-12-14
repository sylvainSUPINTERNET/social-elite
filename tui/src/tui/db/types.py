"""Custom column types."""

import os
from functools import cache

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

import tui.config  # noqa: F401  (loads .env)


@cache
def _fernet() -> Fernet:
    key = os.environ.get("ENCRYPTION_KEY")
    if not key:
        raise RuntimeError(
            "ENCRYPTION_KEY is missing. Generate a key with:\n"
            '  uv run python -c "from cryptography.fernet import Fernet; '
            'print(Fernet.generate_key().decode())"\n'
            "then add it to .env: ENCRYPTION_KEY=..."
        )
    return Fernet(key)


class EncryptedString(TypeDecorator[str]):
    """Text encrypted at rest (Fernet / AES), transparent on the Python side.

    In the database: encrypted token. In the code: the plaintext value.
    Losing ENCRYPTION_KEY = losing the encrypted values.
    """

    impl = Text
    cache_ok = True

    def process_bind_param(self, value: str | None, dialect) -> str | None:
        if value is None:
            return None
        return _fernet().encrypt(value.encode()).decode()

    def process_result_value(self, value: str | None, dialect) -> str | None:
        if value is None:
            return None
        try:
            return _fernet().decrypt(value.encode()).decode()
        except InvalidToken as e:
            raise RuntimeError(
                "Cannot decrypt: ENCRYPTION_KEY differs from the one used when writing."
            ) from e
