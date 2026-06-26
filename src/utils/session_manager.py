"""
Session Manager
Responsibility: Thread-safe Singleton tracking active session state,
such as the currently logged-in user and their active resume.
"""
from threading import Lock
from typing import Optional
from src.models.user import User

class SessionState:
    """Thread-safe Singleton class for tracking active user session variables."""
    _instance = None
    _lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if not cls._instance:
                cls._instance = super(SessionState, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._current_user: Optional[User] = None
        self._active_resume_id: Optional[int] = None
        self._active_session_id: Optional[int] = None
        self._initialized = True

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user

    @current_user.setter
    def current_user(self, user: Optional[User]) -> None:
        self._current_user = user

    @property
    def current_user_id(self) -> Optional[int]:
        return self._current_user.id if self._current_user else None

    @property
    def active_resume_id(self) -> Optional[int]:
        return self._active_resume_id

    @active_resume_id.setter
    def active_resume_id(self, resume_id: Optional[int]) -> None:
        self._active_resume_id = resume_id

    @property
    def active_session_id(self) -> Optional[int]:
        return self._active_session_id

    @active_session_id.setter
    def active_session_id(self, session_id: Optional[int]) -> None:
        self._active_session_id = session_id

    def clear(self) -> None:
        """Clears active session variables on logout."""
        self._current_user = None
        self._active_resume_id = None
        self._active_session_id = None
