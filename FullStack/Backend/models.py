"""
SQLAlchemy ORM models for the OccasionCart backend.

These classes define the shape of the data stored in the database.
Relationships are configured using SQLAlchemy's foreign keys and
relationships so that related objects can be accessed conveniently.
"""

import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship


Base = declarative_base()


class User(Base):
    """Represents a user of the system.

    For simplicity, passwords are stored in plain text. In a real
    application you should never do this—instead, store a secure
    password hash (e.g. using bcrypt).
    """

    __tablename__ = "users"

    id: int = Column(Integer, primary_key=True, index=True)
    username: str = Column(String, unique=True, index=True, nullable=False)
    email: str = Column(String, unique=True, index=True, nullable=False)
    hashed_password: str = Column(String, nullable=False)
    full_name: str = Column(String, nullable=True)
    company_name: str = Column(String, nullable=True)
    created_at: datetime.datetime = Column(
        DateTime, default=datetime.datetime.utcnow, nullable=False
    )

    # relationships
    watchlist_items = relationship("WatchlistItem", back_populates="user")
    api_keys = relationship("ApiKey", back_populates="user")


class Product(Base):
    """Represents a product that can appear in search and trending lists."""

    __tablename__ = "products"

    id: int = Column(Integer, primary_key=True, index=True)
    name: str = Column(String, nullable=False)
    description: str = Column(String, nullable=True)
    category: str = Column(String, nullable=True)
    location: str = Column(String, nullable=True)
    price_min: float = Column(Float, nullable=True)
    price_max: float = Column(Float, nullable=True)
    trend_score: float = Column(Float, default=0.0, nullable=False)
    demand_forecast_next_week: float = Column(Float, default=0.0, nullable=False)
    demand_forecast_next_month: float = Column(Float, default=0.0, nullable=False)
    demand_forecast_seasonal: float = Column(Float, default=0.0, nullable=False)
    ai_insight: str = Column(String, nullable=True)
    created_at: datetime.datetime = Column(
        DateTime, default=datetime.datetime.utcnow, nullable=False
    )

    # relationships
    watchlist_items = relationship("WatchlistItem", back_populates="product")


class WatchlistItem(Base):
    """Represents a user's watchlist entry for a product."""

    __tablename__ = "watchlist_items"

    id: int = Column(Integer, primary_key=True, index=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id: int = Column(Integer, ForeignKey("products.id"), nullable=False)
    current_price: float = Column(Float, nullable=False)
    target_price: float = Column(Float, nullable=False)
    alert_type: str = Column(String, nullable=False)  # price, trend, stock
    trend_direction: str = Column(String, nullable=False)  # up, down, neutral
    change_percent: str = Column(String, nullable=False)
    status: str = Column(String, default="active", nullable=False)  # active, triggered

    # relationships
    user = relationship("User", back_populates="watchlist_items")
    product = relationship("Product", back_populates="watchlist_items")


class ApiKey(Base):
    """Represents an API key issued to a user for programmatic access."""

    __tablename__ = "api_keys"

    id: int = Column(Integer, primary_key=True, index=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False)
    name: str = Column(String, nullable=False)
    key: str = Column(String, unique=True, nullable=False)
    created_at: datetime.datetime = Column(
        DateTime, default=datetime.datetime.utcnow, nullable=False
    )
    last_used: datetime.datetime = Column(DateTime, nullable=True)

    # relationships
    user = relationship("User", back_populates="api_keys")