"""
Auth Service
Responsibility: Coordinates user registrations, login checks, sessions, and preference settings.
Encapsulates encryption and CRUD repository access.
"""
import logging
from typing import Optional
from database.connection import DatabaseManager
from src.models.user import User, Settings
from src.repositories.user_repository import UserRepository
from src.utils.security import SecurityHelper

logger = logging.getLogger(__name__)

class AuthService:
    """Manages active user state, cryptographic validation, and settings configs."""
    
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def register_user(self, email: str, password_raw: str, password_confirm: str) -> Optional[User]:
        """
        Hashes password_raw and registers a new User account, seeding their default Settings.
        Enforces email uniqueness and password confirmation matching.
        """
        logger.info(f"Attempting registration for email: {email}")
        
        # Validations
        if not email or not password_raw or not password_confirm:
            raise ValueError("All fields are required.")
            
        if password_raw != password_confirm:
            raise ValueError("Passwords do not match.")
            
        db = DatabaseManager().get_session()
        try:
            # Check for existing user email
            existing_user = self.user_repo.get_by_email(db, email)
            if existing_user:
                raise ValueError("An account with this email already exists.")
                
            # Create user and hash password
            password_hash = SecurityHelper.hash_password(password_raw)
            user = User(email=email, password_hash=password_hash)
            
            # Save User
            self.user_repo.save(db, user)
            
            # Create default settings mapped to user
            settings = Settings(
                user_id=user.id,
                llm_model_name="gemini-2.5-flash",
                whisper_model_size="base",
                theme="dark",
                default_difficulty="MEDIUM",
                default_interview_mode="TECHNICAL",
                default_question_count=5
            )
            self.user_repo.save_settings(db, settings)
            
            # Commit full transaction
            db.commit()
            logger.info(f"Successfully registered user: {email} with ID {user.id}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to register user: {e}")
            raise e

    def login_user(self, email: str, password_raw: str) -> Optional[User]:
        """
        Checks credentials against stored hash.
        Returns the User object if authenticated, or None on failure.
        """
        logger.info(f"Checking credentials for email: {email}")
        
        if not email or not password_raw:
            raise ValueError("Email and password are required.")
            
        db = DatabaseManager().get_session()
        try:
            user = self.user_repo.get_by_email(db, email)
            if not user:
                logger.warning(f"Login failed: User not found for email: {email}")
                return None
                
            if SecurityHelper.verify_password(password_raw, user.password_hash):
                logger.info(f"Successfully authenticated user: {email}")
                return user
            else:
                logger.warning(f"Login failed: Password verification failed for email: {email}")
                return None
        except Exception as e:
            logger.error(f"Error checking credentials for login: {e}")
            raise e

    def get_settings(self, user_id: int) -> Optional[Settings]:
        """Retrieve user configuration preferences."""
        db = DatabaseManager().get_session()
        try:
            settings = self.user_repo.get_settings(db, user_id)
            return settings
        except Exception as e:
            logger.error(f"Error fetching settings for user_id {user_id}: {e}")
            raise e

    def update_settings(
        self, user_id: int, theme: str, whisper_model: str, llm_model: str,
        default_difficulty: str = "MEDIUM", default_interview_mode: str = "TECHNICAL",
        default_question_count: int = 5
    ) -> Optional[Settings]:
        """Update system options and preferences for a user."""
        logger.info(f"Updating settings for user: {user_id}")
        db = DatabaseManager().get_session()
        try:
            settings = self.user_repo.get_settings(db, user_id)
            if not settings:
                settings = Settings(user_id=user_id)
                
            settings.theme = theme
            settings.whisper_model_size = whisper_model
            settings.llm_model_name = llm_model
            settings.default_difficulty = default_difficulty
            settings.default_interview_mode = default_interview_mode
            settings.default_question_count = default_question_count
            
            self.user_repo.save_settings(db, settings)
            db.commit()
            logger.info(f"Successfully updated settings for user_id {user_id}")
            return settings
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating settings for user_id {user_id}: {e}")
            raise e
