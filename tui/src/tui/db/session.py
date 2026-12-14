import os
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from tui.config import PROJECT_ROOT

DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "social_elite.db"


def get_database_url() -> str:
    """Database URL: DATABASE_URL env var, otherwise a local SQLite file in tui/data/."""
    url = os.environ.get("DATABASE_URL")
    if url:
        return url
    DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"


engine = create_engine(get_database_url())

if engine.dialect.name == "sqlite":
    # SQLite ignores foreign keys (and ON DELETE CASCADE) unless enabled per connection.
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def get_session() -> Iterator[Session]:
    """Session that commits at the end of the block and rolls back on error.

    with get_session() as session:
        session.add(...)
    """
    with SessionLocal() as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
