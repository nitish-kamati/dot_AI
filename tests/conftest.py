"""
Pytest Fixtures Configuration
Responsibility: Configures in-memory database engines for isolated unit testing.
Provides clean SQLAlchemy session fixtures for tests.
"""
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from src.models.base import Base

@pytest.fixture(scope="function")
def test_db():
    """Provides a fresh, isolated in-memory SQLite database session for a unit test."""
    engine = create_engine("sqlite:///:memory:")
    
    # Enforce constraints
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()
        
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
