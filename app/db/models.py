"""All SQLAlchemy models. Alembic reads this module to generate migrations."""

from sqlalchemy import Column, Integer, String

from db.base import Base, TimestampMixin  # noqa: F401

class Business(Base, TimestampMixin):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    country = Column(String, nullable=True)

    def __repr__(self):
        return f"<Business(id={self.id}, name={self.name})>"