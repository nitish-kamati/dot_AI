"""
Analytics Controller
Responsibility: Maps analytics UI views to the AnalyticsService.
Triggers report exports on background worker threads.
"""
import logging
from PyQt6.QtCore import QObject, QThread, pyqtSignal
from src.services.analytics_service import AnalyticsService

logger = logging.getLogger(__name__)

class ExportWorker(QThread):
    """Background thread worker to export analytics summaries to PDF or JSON."""
    finished = pyqtSignal(bool, str)

    def __init__(self, analytics_service: AnalyticsService, session_id: int, format_type: str, path: str):
        super().__init__()
        self.analytics_service = analytics_service
        self.session_id = session_id
        self.format_type = format_type
        self.path = path

    def run(self) -> None:
        logger.info(f"Report export thread started. Format: {self.format_type}")
        try:
            if self.format_type.lower() == "pdf":
                success = self.analytics_service.export_session_pdf(self.session_id, self.path)
            else:
                success = self.analytics_service.export_session_json(self.session_id, self.path)
                
            if success:
                self.finished.emit(True, f"Report successfully saved to {self.path}")
            else:
                self.finished.emit(False, "Report generation failed.")
        except Exception as e:
            logger.error(f"Error in export thread: {e}")
            self.finished.emit(False, str(e))


class AnalyticsController(QObject):
    """Coordinates dashboard analytics views and PDF/JSON data exports."""
    export_completed = pyqtSignal(bool, str)

    def __init__(self, analytics_service: AnalyticsService):
        super().__init__()
        self.analytics_service = analytics_service
        self._worker = None

    def export_report(self, session_id: int, format_type: str, path: str) -> None:
        """Triggers report serialization and file save on a background thread worker."""
        logger.info(f"Triggering {format_type} report export to: {path}")
        self._worker = ExportWorker(self.analytics_service, session_id, format_type, path)
        self._worker.finished.connect(self._on_export_finished)
        self._worker.start()

    def _on_export_finished(self, success: bool, message: str) -> None:
        """Handles completion signals from background export worker."""
        logger.info(f"Report export completed. Success: {success}, Message: {message}")
        self.export_completed.emit(success, message)
