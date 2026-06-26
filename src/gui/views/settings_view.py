"""
Settings View
Responsibility: Lets users customize system settings, default models,
Whisper transcription sizes, app themes, and default interview options.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QComboBox, QCheckBox
from PyQt6.QtCore import pyqtSignal

class SettingsView(QWidget):
    """System preferences screen view."""
    back_clicked = pyqtSignal()
    save_settings = pyqtSignal(dict) # Emits configured values dictionary

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up preference forms."""
        layout = QVBoxLayout()
        
        # Navigation header
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(self.back_btn)
        
        layout.addStretch()
        
        # Title
        title = QLabel("Application Settings")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)
        
        # LLM selection
        layout.addWidget(QLabel("Primary LLM Model:"))
        self.llm_select = QComboBox()
        self.llm_select.addItems(["gemini-2.5-flash", "gemini-2.5-pro"])
        layout.addWidget(self.llm_select)
        
        # Local LLM checkbox (disabled for V1)
        self.local_llm_check = QCheckBox("Enable Local LLM Inference (Ollama) [V2 Out of Scope]")
        self.local_llm_check.setEnabled(False)
        layout.addWidget(self.local_llm_check)
        
        # Whisper model size
        layout.addWidget(QLabel("Local Whisper Model Size (Transcription speed/accuracy tradeoff):"))
        self.whisper_select = QComboBox()
        self.whisper_select.addItems(["tiny", "base", "small", "medium"])
        self.whisper_select.setCurrentText("base")
        layout.addWidget(self.whisper_select)
        
        # Theme selection
        layout.addWidget(QLabel("UI Interface Theme:"))
        self.theme_select = QComboBox()
        self.theme_select.addItems(["dark", "light"])
        layout.addWidget(self.theme_select)
        
        # Default interview configuration fields
        layout.addWidget(QLabel("Default Interview Category:"))
        self.default_mode_select = QComboBox()
        self.default_mode_select.addItems(["TECHNICAL", "HR", "BEHAVIORAL", "MIXED"])
        layout.addWidget(self.default_mode_select)
        
        layout.addWidget(QLabel("Default Difficulty Level:"))
        self.default_diff_select = QComboBox()
        self.default_diff_select.addItems(["EASY", "MEDIUM", "HARD"])
        layout.addWidget(self.default_diff_select)
        
        layout.addWidget(QLabel("Default Question Count:"))
        self.default_count_select = QComboBox()
        self.default_count_select.addItems(["5", "10", "15"])
        layout.addWidget(self.default_count_select)
        
        # Save Button
        self.save_btn = QPushButton("Save Settings Configuration")
        self.save_btn.setObjectName("PrimaryActionButton")
        self.save_btn.clicked.connect(self._on_save_clicked)
        layout.addWidget(self.save_btn)
        
        # Save confirmation status label
        self.status_label = QLabel("")
        self.status_label.setObjectName("StatusLabel")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        self.setLayout(layout)

    def load_settings(self, settings_data: dict) -> None:
        """Sets form fields matching loaded user settings."""
        self.llm_select.setCurrentText(settings_data.get("llm_model_name", "gemini-2.5-flash"))
        self.whisper_select.setCurrentText(settings_data.get("whisper_model_size", "base"))
        self.theme_select.setCurrentText(settings_data.get("theme", "dark"))
        self.default_mode_select.setCurrentText(settings_data.get("default_interview_mode", "TECHNICAL"))
        self.default_diff_select.setCurrentText(settings_data.get("default_difficulty", "MEDIUM"))
        self.default_count_select.setCurrentText(str(settings_data.get("default_question_count", 5)))
        self.status_label.setText("")

    def show_success(self, message: str) -> None:
        """Displays update confirmation."""
        self.status_label.setText(message)
        self.status_label.setStyleSheet("color: #22c55e;")

    def _on_save_clicked(self) -> None:
        """Emits changed fields dictionary."""
        settings_dict = {
            "llm_model_name": self.llm_select.currentText(),
            "whisper_model_size": self.whisper_select.currentText(),
            "theme": self.theme_select.currentText(),
            "default_difficulty": self.default_diff_select.currentText(),
            "default_interview_mode": self.default_mode_select.currentText(),
            "default_question_count": int(self.default_count_select.currentText())
        }
        self.save_settings.emit(settings_dict)
