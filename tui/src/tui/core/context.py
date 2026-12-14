"""Current account selection (`accounts use`).

Resolution order for the account to use:
1. explicit value (e.g. --account option)
2. SOCIAL_ELITE_ACCOUNT environment variable
3. current account saved in the user config (`accounts use <email>`)
"""

import os
from enum import StrEnum

from tui.core.accounts import list_accounts, normalize_email
from tui.core.user_config import UserConfig

ENV_VAR = "SOCIAL_ELITE_ACCOUNT"


class Source(StrEnum):
    OPTION = "--account option"
    ENV = f"{ENV_VAR} env var"
    CONFIG = "user config"


class NoAccountSelected(Exception):
    pass


class UnknownAccount(Exception):
    pass


def _ensure_exists(email: str) -> str:
    email = normalize_email(email)
    if email not in list_accounts():
        raise UnknownAccount(email)
    return email


def get_current_account() -> str | None:
    """Account saved by `accounts use` (not checked against the database)."""
    return UserConfig.load().current_account


def set_current_account(email: str) -> str:
    email = _ensure_exists(email)
    config = UserConfig.load()
    config.current_account = email
    config.save()
    return email


def clear_current_account() -> None:
    config = UserConfig.load()
    config.current_account = None
    config.save()


def resolve_account(explicit: str | None = None) -> tuple[str, Source]:
    """Account to use for a command, and where it came from."""
    if explicit:
        candidate, source = explicit, Source.OPTION
    elif os.environ.get(ENV_VAR):
        candidate, source = os.environ[ENV_VAR], Source.ENV
    elif current := get_current_account():
        candidate, source = current, Source.CONFIG
    else:
        raise NoAccountSelected()
    return _ensure_exists(candidate), source
