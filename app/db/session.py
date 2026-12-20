import os
from collections.abc import Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, Engine, create_engine, make_url
from sqlalchemy.orm import Session

# Never overrides variables already set in the environment.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def get_database_url() -> URL:
    raw = os.environ.get("DATABASE_URL")
    if not raw:
        raise RuntimeError("DATABASE_URL is not set (see app/.env.example).")
    # Hosts usually provide postgres:// or postgresql://: select the psycopg 3 driver.
    if raw.startswith("postgres://"):
        raw = raw.replace("postgres://", "postgresql://", 1)
    url = make_url(raw)
    if url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    return url


@cache
def get_engine() -> Engine:
    """One engine (and connection pool) per process, created on first use."""
    return create_engine(
        get_database_url(),
        pool_pre_ping=True,  # replace connections dropped by the server
        pool_recycle=1800,
        connect_args={"connect_timeout": 10},
    )


@contextmanager
def get_session() -> Iterator[Session]:
    """One transaction: commits at the end of the block, rolls back on error."""
    with Session(get_engine(), expire_on_commit=False) as session, session.begin():
        yield session
