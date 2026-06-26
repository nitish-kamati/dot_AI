"""
Main Window View
Responsibility: Shell window container managing the central stacked widgets panel.
Facilitates page switches between splash, login, dashboard, active interview arena, and analytics.
"""
import os
import logging
from PyQt6.QtWidgets import QMainWindow, QStackedWidget
from src.gui.views.splash_screen import SplashScreen
from src.gui.views.login_view import LoginView
from src.gui.views.dashboard_view import DashboardView
from src.gui.views.resume_upload_view import ResumeUploadView
from src.gui.views.resume_analysis_view import ResumeAnalysisView
from src.gui.views.interview_config_view import InterviewConfigView
from src.gui.views.interview_screen import InterviewScreen
from src.gui.views.analytics_view import AnalyticsView
from src.gui.views.settings_view import SettingsView
from src.gui.views.interview_result_view import InterviewResultView

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    """The master application window hosting view sheets within a QStackedWidget."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dot-AI Interview Coach")
        self.resize(1024, 768)
        self.init_ui()

    def init_ui(self) -> None:
        """Instantiates all view sheets and registers index routes."""
        self.stacked_widget = QStackedWidget()
        
        # Instantiate views
        self.splash_screen = SplashScreen()
        self.login_view = LoginView()
        self.dashboard_view = DashboardView()
        self.resume_upload_view = ResumeUploadView()
        self.resume_analysis_view = ResumeAnalysisView()
        self.interview_config_view = InterviewConfigView()
        self.interview_screen = InterviewScreen()
        self.analytics_view = AnalyticsView()
        self.settings_view = SettingsView()
        self.interview_result_view = InterviewResultView()
        
        # Add to stack
        self.stacked_widget.addWidget(self.splash_screen)          # Index 0
        self.stacked_widget.addWidget(self.login_view)             # Index 1
        self.stacked_widget.addWidget(self.dashboard_view)          # Index 2
        self.stacked_widget.addWidget(self.resume_upload_view)      # Index 3
        self.stacked_widget.addWidget(self.resume_analysis_view)    # Index 4
        self.stacked_widget.addWidget(self.interview_config_view)   # Index 5
        self.stacked_widget.addWidget(self.interview_screen)        # Index 6
        self.stacked_widget.addWidget(self.analytics_view)         # Index 7
        self.stacked_widget.addWidget(self.settings_view)          # Index 8
        self.stacked_widget.addWidget(self.interview_result_view)   # Index 9
        
        self.setCentralWidget(self.stacked_widget)
        
        # Apply stylesheet QSS
        self.apply_theme()
        
        # Start at Splash screen
        self.show_splash()

    def apply_theme(self) -> None:
        """Loads resource styles.qss and applies standard stylesheet styling."""
        qss_path = "src/gui/resources/styles.qss"
        if os.path.exists(qss_path):
            try:
                with open(qss_path, "r", encoding="utf-8") as f:
                    self.setStyleSheet(f.read())
                logger.info("Successfully loaded and applied QSS dark theme.")
            except Exception as e:
                logger.error(f"Error loading stylesheet QSS: {e}")
        else:
            logger.warning("QSS Stylesheet file missing. Falling back to default system layouts.")

    def show_splash(self) -> None:
        self.stacked_widget.setCurrentIndex(0)

    def show_login(self) -> None:
        self.stacked_widget.setCurrentIndex(1)

    def show_dashboard(self) -> None:
        self.stacked_widget.setCurrentIndex(2)

    def show_resume_upload(self) -> None:
        self.stacked_widget.setCurrentIndex(3)

    def show_resume_analysis(self) -> None:
        self.stacked_widget.setCurrentIndex(4)

    def show_interview_config(self) -> None:
        self.stacked_widget.setCurrentIndex(5)

    def show_interview_screen(self) -> None:
        self.stacked_widget.setCurrentIndex(6)

    def show_analytics(self) -> None:
        self.stacked_widget.setCurrentIndex(7)

    def show_settings(self) -> None:
        self.stacked_widget.setCurrentIndex(8)

    def show_interview_result(self) -> None:
        self.stacked_widget.setCurrentIndex(9)
