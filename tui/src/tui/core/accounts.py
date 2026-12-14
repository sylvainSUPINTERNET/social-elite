"""Social Elite accounts."""

import re

from sqlalchemy import select

from tui.db import Account, get_session

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AccountAlreadyExists(Exception):
    pass


class AccountNotFound(Exception):
    pass


def is_valid_email(value: str) -> bool:
    return bool(_EMAIL_RE.match(value.strip()))


def normalize_email(email: str) -> str:
    email = email.strip().lower()
    if not is_valid_email(email):
        raise ValueError(f"Invalid email: {email}")
    return email


def list_accounts() -> list[str]:
    """Emails of the accounts stored in the database, sorted."""
    with get_session() as session:
        return list(session.scalars(select(Account.email).order_by(Account.email)))


def account_exists(email: str) -> bool:
    with get_session() as session:
        return session.scalar(select(Account.id).where(Account.email == normalize_email(email))) is not None


def create_account(email: str) -> Account:
    email = normalize_email(email)
    with get_session() as session:
        if session.scalar(select(Account.id).where(Account.email == email)) is not None:
            raise AccountAlreadyExists(email)
        account = Account(email=email)
        session.add(account)
    return account
