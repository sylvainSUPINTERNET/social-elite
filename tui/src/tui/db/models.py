from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from tui.db.base import Base, TimestampMixin
from tui.db.types import EncryptedString


class Account(TimestampMixin, Base):
    """A Social Elite user account."""

    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)

    connections: Mapped[list["Connection"]] = relationship(
        back_populates="account", cascade="all, delete-orphan"
    )
    agents: Mapped[list["Agent"]] = relationship(back_populates="account")

    def __repr__(self) -> str:
        return f"Account(id={self.id}, email={self.email!r})"


class Connection(TimestampMixin, Base):
    """A platform (YouTube, TikTok...) connected to an account, with its OAuth refresh token."""

    __tablename__ = "connections"
    __table_args__ = (
        # Several connections per provider are allowed (e.g. two YouTube channels),
        # but the same platform account only once per Social Elite account.
        UniqueConstraint(
            "account_id", "provider", "external_id", name="uq_connections_account_provider_external"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(50))  # see tui.core.providers.Provider
    external_id: Mapped[str] = mapped_column(String(255))  # id on the platform (Google `sub`...)
    display_name: Mapped[str | None] = mapped_column(String(255))  # e.g. Google email, channel name
    refresh_token: Mapped[str] = mapped_column(EncryptedString)
    scopes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | revoked

    account: Mapped[Account] = relationship(back_populates="connections")

    def __repr__(self) -> str:
        return (
            f"Connection(id={self.id}, account_id={self.account_id}, "
            f"provider={self.provider!r}, display_name={self.display_name!r})"
        )


class Agent(TimestampMixin, Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    status: Mapped[str] = mapped_column(String(20), default="running")

    account: Mapped[Account] = relationship(back_populates="agents")

    def __repr__(self) -> str:
        return f"Agent(id={self.id}, account_id={self.account_id}, status={self.status!r})"
