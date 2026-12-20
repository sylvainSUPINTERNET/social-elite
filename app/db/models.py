"""All SQLAlchemy models. Alembic reads this module to generate migrations."""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, relationship

from db.base import Base, TimestampMixin  # noqa: F401

class Business(Base, TimestampMixin):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    country = Column(String, nullable=True)
    products = relationship("Product", back_populates="business")

    def __repr__(self):
        return f"<Business(id={self.id}, name={self.name})>"

class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Integer, nullable=False)
    stock_quantity = Column(Integer, nullable=False)
    weight = Column(Integer, nullable=True)
    dimensions = Column(String, nullable=True)
    sku = Column(String, nullable=False)
    business_id = Column(ForeignKey("businesses.id"), nullable=False, index=True)
    business: Mapped["Business"] = relationship(back_populates="products")


    def __repr__(self):
        return f"<Product(id={self.id}, name={self.name})>"