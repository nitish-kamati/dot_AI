"""
Splash Screen View
Responsibility: Displayed during application initialization.
Shows developer logos, version info, and initializes database seeds on startup.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, pyqtSignal

class SplashScreen(QWidget):
    """Initial loader widget with a progression meter."""
    initialization_complete = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up splash view layouts and loading bar widgets."""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # App Title
        self.title_label = QLabel("Dot-AI Interview Coach")
        self.title_label.setObjectName("SplashTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)
        
        # Subtitle
        self.subtitle_label = QLabel("Loading models & local database...")
        self.subtitle_label.setObjectName("SplashSubtitle")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.subtitle_label)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(10)
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)

    def update_progress(self, val: int, status_text: str = "") -> None:
        """Allows external bootstrappers to update load progress and status logs."""
        self.progress_bar.setValue(val)
        if status_text:
            self.subtitle_label.setText(status_text)
            
        if val >= 100:
            self.initialization_complete.emit()
            
    def keyPressEvent(self, event) -> None:
        """Overrides keypresses during splash to avoid sudden dismissals."""
        event.ignore()
