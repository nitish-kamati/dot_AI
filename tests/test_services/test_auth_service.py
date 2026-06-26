"""
Auth Service Tests
Responsibility: Verifies registration hashing, credentials validation,
email uniqueness, and settings configuration creations.
"""
import pytest
from src.services.auth_service import AuthService
from src.repositories.user_repository import UserRepository
from src.utils.session_manager import SessionState
from database.connection import DatabaseManager

# Mock connection session for services
class MockDatabaseManager:
    def __init__(self, session):
        self.session = session
    def get_session(self):
        return self.session

def test_user_registration_and_login(test_db, monkeypatch):
    """Verifies that registration stores hashed keys and login authenticates correctly."""
    # 1. Mock the DatabaseManager scoped session return
    mock_db = MockDatabaseManager(test_db)
    monkeypatch.setattr("src.services.auth_service.DatabaseManager", lambda: mock_db)
    
    user_repo = UserRepository()
    auth_service = AuthService(user_repo)
    
    # 2. Register new account
    email = "test@dotai.com"
    pwd = "securepassword123"
    
    user = auth_service.register_user(email, pwd, pwd)
    assert user is not None
    assert user.id is not None
    assert user.email == email
    assert user.password_hash != pwd # Password must be hashed!
    
    # 3. Check for unique email validation
    with pytest.raises(ValueError, match="An account with this email already exists"):
        auth_service.register_user(email, pwd, pwd)
        
    # 4. Check for matching confirm password validation
    with pytest.raises(ValueError, match="Passwords do not match"):
        auth_service.register_user("other@dotai.com", pwd, "differentpwd")
        
    # 5. Authenticate with correct credentials
    login_user = auth_service.login_user(email, pwd)
    assert login_user is not None
    assert login_user.id == user.id
    
    # 6. Verify credentials check fails on incorrect passwords
    failed_user = auth_service.login_user(email, "wrongpassword")
    assert failed_user is None
