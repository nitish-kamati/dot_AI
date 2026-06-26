"""
Interview Configuration View
Responsibility: Lets users customize the mock session parameters (job role, difficulty, time limits).
Saves session options and registers the setup configurations.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QSpinBox, QRadioButton, QButtonGroup
from PyQt6.QtCore import pyqtSignal

class InterviewConfigView(QWidget):
    """Configuration selector view for setting up interview sessions."""
    back_clicked = pyqtSignal()
    start_session = pyqtSignal(dict) # Emits configuration dictionary

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up setup forms."""
        layout = QVBoxLayout()
        
        # Navigation header
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(self.back_btn)
        
        layout.addStretch()
        
        # Title
        title = QLabel("Configure Mock Interview")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)
        
        # Job Role selector
        layout.addWidget(QLabel("Target Job Role:"))
        self.role_select = QComboBox()
        layout.addWidget(self.role_select)
        
        # Difficulty selection
        layout.addWidget(QLabel("Difficulty Level:"))
        self.diff_select = QComboBox()
        self.diff_select.addItems(["EASY", "MEDIUM", "HARD"])
        layout.addWidget(self.diff_select)
        
        # Interview Type selection
        layout.addWidget(QLabel("Interview Type:"))
        self.type_select = QComboBox()
        self.type_select.addItems(["TECHNICAL", "HR", "BEHAVIORAL", "MIXED"])
        layout.addWidget(self.type_select)
        
        # Number of Questions
        layout.addWidget(QLabel("Number of Questions:"))
        self.qs_combo = QComboBox()
        self.qs_combo.addItems(["5", "10", "15"])
        layout.addWidget(self.qs_combo)
        
        # Input Mode: Voice/Text Toggle
        layout.addWidget(QLabel("Answer Input Mode:"))
        mode_layout = QHBoxLayout()
        self.voice_mode_radio = QRadioButton("Voice Recording (Speech-to-Text) [Phase 4 Out of Scope]")
        self.voice_mode_radio.setEnabled(False)
        self.text_mode_radio = QRadioButton("Keyboard Ingestion (Text)")
        self.text_mode_radio.setChecked(True)
        
        self.mode_group = QButtonGroup(self)
        self.mode_group.addButton(self.voice_mode_radio)
        self.mode_group.addButton(self.text_mode_radio)
        
        mode_layout.addWidget(self.voice_mode_radio)
        mode_layout.addWidget(self.text_mode_radio)
        layout.addLayout(mode_layout)
        
        # Answer time limit
        layout.addWidget(QLabel("Answer Time Limit (Seconds):"))
        self.time_limit = QSpinBox()
        self.time_limit.setRange(30, 300)
        self.time_limit.setValue(60)
        self.time_limit.setSuffix(" seconds")
        layout.addWidget(self.time_limit)
        
        # Start button
        self.start_btn = QPushButton("Begin Mock Interview Session")
        self.start_btn.setObjectName("PrimaryActionButton")
        self.start_btn.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_btn)
        
        layout.addStretch()
        self.setLayout(layout)

    def populate_roles(self, roles_list: list) -> None:
        """Populates the job role dropdown selection from seeded data."""
        self.role_select.clear()
        for role_id, title in roles_list:
            self.role_select.addItem(title, userData=role_id)

    def _on_start_clicked(self) -> None:
        """Assembles variables into dict and emits start_session signal."""
        config_data = {
            "role_id": self.role_select.currentData(),
            "role_title": self.role_select.currentText(),
            "difficulty": self.diff_select.currentText(),
            "interview_type": self.type_select.currentText(),
            "total_questions": int(self.qs_combo.currentText()),
            "voice_mode": False,  # Hardcode text mode for Phase 3
            "time_limit": self.time_limit.value()
        }
        self.start_session.emit(config_data)
