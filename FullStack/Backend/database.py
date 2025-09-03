"""
Database configuration using SQLAlchemy.

This module sets up the SQLAlchemy engine and session factory for the
application. A SQLite database is used by default for simplicity, but
this can be swapped out for any other SQLAlchemy‑compatible database
by modifying the URL and connection arguments.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# SQLite database stored in the current working directory. Using
# `check_same_thread=False` allows the database connection to be
# reused across threads, which FastAPI's background tasks rely on.
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# SessionLocal is a factory that can create new Session objects when
# called. Sessions handle the conversations with the database and must
# be closed after use.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)