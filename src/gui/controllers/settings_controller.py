"""
Settings Controller
Responsibility: Maps settings view configuration actions to the AuthService.
"""
import logging
from PyQt6.QtCore import QObject, pyqtSignal, QThread
from src.services.auth_service import AuthService

logger = logging.getLogger(__name__)

class SaveSettingsWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, auth_service: AuthService, user_id: int, settings_dict: dict):
        super().__init__()
        self.auth_service = auth_service
        self.user_id = user_id
        self.settings_dict = settings_dict

    def run(self):
        try:
            self.auth_service.update_settings(
                user_id=self.user_id,
                theme=self.settings_dict.get("theme", "dark"),
                whisper_model=self.settings_dict.get("whisper_model_size", "base"),
                llm_model=self.settings_dict.get("llm_model_name", "gemini-2.5-flash"),
                default_difficulty=self.settings_dict.get("default_difficulty", "MEDIUM"),
                default_interview_mode=self.settings_dict.get("default_interview_mode", "TECHNICAL"),
                default_question_count=int(self.settings_dict.get("default_question_count", 5))
            )
            self.finished.emit(True, "Settings saved successfully.")
        except Exception as e:
            logger.error(f"Error in saving settings thread: {e}")
            self.finished.emit(False, str(e))

class SettingsController(QObject):
    settings_saved = pyqtSignal(bool, str)
    settings_loaded = pyqtSignal(dict)

    def __init__(self, auth_service: AuthService):
        super().__init__()
        self.auth_service = auth_service
        self._worker = None

    def load_user_settings(self, user_id: int):
        try:
            settings = self.auth_service.get_settings(user_id)
            if settings:
                settings_dict = {
                    "theme": settings.theme,
                    "whisper_model_size": settings.whisper_model_size,
                    "llm_model_name": settings.llm_model_name,
                    "default_difficulty": settings.default_difficulty,
                    "default_interview_mode": settings.default_interview_mode,
                    "default_question_count": settings.default_question_count
                }
                self.settings_loaded.emit(settings_dict)
        except Exception as e:
            logger.error(f"Error loading user settings in controller: {e}")

    def save_user_settings(self, user_id: int, settings_dict: dict):
        self._worker = SaveSettingsWorker(self.auth_service, user_id, settings_dict)
        self._worker.finished.connect(self._on_save_finished)
        self._worker.start()

    def _on_save_finished(self, success: bool, message: str):
        self.settings_saved.emit(success, message)
