"""
Resume Controller
Responsibility: Directs resume uploads and parsing workflows.
Spawns background QThreads to prevent blocking PyQt views during LLM parsing.
"""
import logging
from PyQt6.QtCore import QObject, QThread, pyqtSignal
from src.services.resume_service import ResumeService

logger = logging.getLogger(__name__)

class ResumeParseWorker(QThread):
    """Background thread executor for parsing raw resume content using Gemini."""
    finished = pyqtSignal(bool, str) # Success flag, status message

    def __init__(self, resume_service: ResumeService, user_id: int, file_path: str):
        super().__init__()
        self.resume_service = resume_service
        self.user_id = user_id
        self.file_path = file_path

    def run(self) -> None:
        """Executes long-running text extraction and LLM parser calls."""
        logger.info("Resume parsing thread worker started.")
        try:
            # Invokes service method
            result = self.resume_service.upload_and_parse_resume(self.user_id, self.file_path)
            if result:
                self.finished.emit(True, "Resume successfully parsed.")
            else:
                self.finished.emit(False, "Parsing returned empty result.")
        except Exception as e:
            logger.error(f"Error in background parsing thread: {e}")
            self.finished.emit(False, str(e))


class ResumeController(QObject):
    """Controls resume views, triggering uploads and starting background parse threads."""
    parse_started = pyqtSignal()
    parse_completed = pyqtSignal(bool, str)

    def __init__(self, resume_service: ResumeService):
        super().__init__()
        self.resume_service = resume_service
        self._worker = None

    def start_parse_resume(self, user_id: int, file_path: str) -> None:
        """Launches background thread worker to parse resume file path."""
        logger.info(f"Triggering resume parsing for file: {file_path}")
        self.parse_started.emit()
        
        self._worker = ResumeParseWorker(self.resume_service, user_id, file_path)
        self._worker.finished.connect(self._on_parse_finished)
        self._worker.start()

    def _on_parse_finished(self, success: bool, message: str) -> None:
        """Handles completion signals from background thread."""
        logger.info(f"Background resume parsing finished. Success: {success}, Message: {message}")
        self.parse_completed.emit(success, message)
