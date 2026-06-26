"""
Base Repository Interface
Responsibility: Defines the generic CRUD base class for all repositories, wrapping database queries.
"""
from typing import Generic, TypeVar, List, Optional
from sqlalchemy.orm import Session
from src.models.base import Base

T = TypeVar("T", bound=Base)

class BaseRepository(Generic[T]):
    """Generic repository providing basic CRUD operations."""
    
    def __init__(self, model_class: type[T]):
        self.model_class = model_class

    def get_by_id(self, db: Session, entity_id: int) -> Optional[T]:
        """Fetch a single record by primary key integer ID."""
        return db.get(self.model_class, entity_id)

    def get_all(self, db: Session) -> List[T]:
        """Fetch all records for this entity type."""
        return list(db.query(self.model_class).all())

    def save(self, db: Session, entity: T) -> T:
        """Create or update an entity in the session."""
        db.add(entity)
        db.flush()  # Populates autoincremented keys without committing transactions
        return entity

    def delete(self, db: Session, entity: T) -> None:
        """Remove an entity from the database session."""
        db.delete(entity)
        db.flush()
