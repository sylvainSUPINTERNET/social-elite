"""Platforms (YouTube, TikTok...) connected to an account."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select

from tui.core.accounts import AccountNotFound, normalize_email
from tui.core.oauth import Tokens
from tui.db import Account, Connection, get_session


@dataclass(frozen=True)
class ConnectionInfo:
    """Read-only view of a connection (no token)."""

    id: int
    provider: str
    display_name: str | None
    status: str
    connected_at: datetime


def _info(c: Connection) -> ConnectionInfo:
    return ConnectionInfo(c.id, c.provider, c.display_name, c.status, c.created_at)


def save_connection(account_email: str, provider: str, tokens: Tokens) -> tuple[ConnectionInfo, bool]:
    """Connect a platform account to an account, or refresh its token if already connected.

    Returns (connection, created).
    """
    if tokens.refresh_token is None:
        raise ValueError("No refresh token to store.")
    email = normalize_email(account_email)
    with get_session() as session:
        account = session.scalar(select(Account).where(Account.email == email))
        if account is None:
            raise AccountNotFound(email)
        connection = session.scalar(
            select(Connection).where(
                Connection.account_id == account.id,
                Connection.provider == provider,
                Connection.external_id == tokens.subject,
            )
        )
        created = connection is None
        if created:
            connection = Connection(account=account, provider=provider, external_id=tokens.subject)
            session.add(connection)
        connection.display_name = tokens.email
        connection.refresh_token = tokens.refresh_token
        connection.scopes = tokens.scope
        connection.status = "active"
        session.flush()  # assign id / timestamps before building the view
        session.refresh(connection)
        return _info(connection), created


def list_connections(account_email: str, provider: str | None = None) -> list[ConnectionInfo]:
    email = normalize_email(account_email)
    with get_session() as session:
        query = (
            select(Connection)
            .join(Connection.account)
            .where(Account.email == email)
            .order_by(Connection.provider, Connection.display_name)
        )
        if provider:
            query = query.where(Connection.provider == provider)
        return [_info(c) for c in session.scalars(query)]


def remove_connection(account_email: str, connection_id: int) -> bool:
    """Delete a connection (and its token) from the database. Returns False if not found."""
    email = normalize_email(account_email)
    with get_session() as session:
        connection = session.scalar(
            select(Connection)
            .join(Connection.account)
            .where(Account.email == email, Connection.id == connection_id)
        )
        if connection is None:
            return False
        session.delete(connection)
        return True
