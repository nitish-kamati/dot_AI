"""
Auth Controller
Responsibility: Bridges credentials GUI views with the AuthService.
Emits Qt Signals to update screens upon validation changes.
"""
import logging
from PyQt6.QtCore import QObject, pyqtSignal
from src.services.auth_service import AuthService
from src.utils.session_manager import SessionState

logger = logging.getLogger(__name__)

class AuthController(QObject):
    """Coordinates authentication transitions and updates display views."""
    login_success = pyqtSignal(int)      # Emits logged-in user_id
    login_failed = pyqtSignal(str)       # Emits error description
    register_success = pyqtSignal(str)   # Emits confirmation message
    register_failed = pyqtSignal(str)    # Emits validation error description

    def __init__(self, auth_service: AuthService):
        super().__init__()
        self.auth_service = auth_service

    def handle_login(self, email: str, password_raw: str) -> None:
        """Invokes AuthService to authenticate email and password."""
        logger.info(f"UI Controller processing login for: {email}")
        try:
            user = self.auth_service.login_user(email, password_raw)
            if user:
                # Store logged in user in SessionState
                session = SessionState()
                session.current_user = user
                
                # If user has an uploaded resume, cache it in session
                if user.resumes:
                    # Cache last uploaded resume ID
                    last_resume = sorted(user.resumes, key=lambda r: r.upload_timestamp)[-1]
                    session.active_resume_id = last_resume.id
                    
                self.login_success.emit(user.id)
            else:
                self.login_failed.emit("Invalid email or password.")
        except Exception as e:
            logger.error(f"Error handling login: {e}")
            self.login_failed.emit(str(e))

    def handle_register(self, email: str, password_raw: str, password_confirm: str) -> None:
        """Invokes AuthService to register a new user account."""
        logger.info(f"UI Controller processing registration for: {email}")
        try:
            user = self.auth_service.register_user(email, password_raw, password_confirm)
            if user:
                self.register_success.emit("Registration successful. Please sign in.")
            else:
                self.register_failed.emit("Failed to create account.")
        except Exception as e:
            logger.error(f"Error handling registration: {e}")
            self.register_failed.emit(str(e))
