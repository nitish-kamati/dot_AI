"""
User Repository
Responsibility: CRUD database operations and queries for User and Settings models.
"""
from typing import Optional
from sqlalchemy.orm import Session
from src.models.user import User, Settings
from src.repositories.base_repository import BaseRepository

class UserRepository(BaseRepository[User]):
    """Data access repository for User accounts and configuration records."""
    
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        """Retrieve a User by their email string address."""
        # Placeholder query
        return db.query(User).filter(User.email == email).first()

    def get_settings(self, db: Session, user_id: int) -> Optional[Settings]:
        """Fetch settings configurations mapped to a user ID."""
        # Placeholder query
        return db.query(Settings).filter(Settings.user_id == user_id).first()

    def save_settings(self, db: Session, settings: Settings) -> Settings:
        """Saves settings configuration in database session."""
        db.add(settings)
        db.flush()
        return settings
