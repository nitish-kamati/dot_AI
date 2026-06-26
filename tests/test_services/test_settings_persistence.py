"""
Settings Persistence Tests
Responsibility: Verifies settings preferences CRUD operations via AuthService and UserRepository.
"""
import pytest
from src.services.auth_service import AuthService
from src.repositories.user_repository import UserRepository
from database.connection import DatabaseManager

class MockDatabaseManager:
    def __init__(self, session):
        self.session = session
    def get_session(self):
        return self.session

def test_settings_persistence(test_db, monkeypatch):
    mock_db = MockDatabaseManager(test_db)
    monkeypatch.setattr("src.services.auth_service.DatabaseManager", lambda: mock_db)
    
    user_repo = UserRepository()
    auth_service = AuthService(user_repo)
    
    # 1. Register a user (creates default settings)
    email = "settings@dotai.com"
    pwd = "password123"
    user = auth_service.register_user(email, pwd, pwd)
    assert user is not None
    
    # 2. Verify default settings are set
    settings = auth_service.get_settings(user.id)
    assert settings is not None
    assert settings.theme == "dark"
    assert settings.llm_model_name == "gemini-2.5-flash"
    assert settings.whisper_model_size == "base"
    assert settings.default_difficulty == "MEDIUM"
    assert settings.default_interview_mode == "TECHNICAL"
    assert settings.default_question_count == 5
    
    # 3. Update settings
    auth_service.update_settings(
        user_id=user.id,
        theme="light",
        whisper_model="tiny",
        llm_model="gemini-2.5-pro",
        default_difficulty="HARD",
        default_interview_mode="BEHAVIORAL",
        default_question_count=10
    )
    
    # 4. Verify settings are updated and persistent
    updated_settings = auth_service.get_settings(user.id)
    assert updated_settings is not None
    assert updated_settings.theme == "light"
    assert updated_settings.whisper_model_size == "tiny"
    assert updated_settings.llm_model_name == "gemini-2.5-pro"
    assert updated_settings.default_difficulty == "HARD"
    assert updated_settings.default_interview_mode == "BEHAVIORAL"
    assert updated_settings.default_question_count == 10
