"""
ORM Declarative Base
Responsibility: Defines the core declarative base from which all models inherit.
"""
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database schema entities."""
    pass
