"""
Resume Analysis View
Responsibility: Displays parsed skills, candidate experience summary,
and career gap analytics returned from the AI Engine.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QTextBrowser, QHBoxLayout
from PyQt6.QtCore import pyqtSignal

class ResumeAnalysisView(QWidget):
    """Resume analytical findings screen view."""
    back_clicked = pyqtSignal()
    start_interview_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up parsed findings display layouts."""
        layout = QVBoxLayout()
        
        # Navigation header
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(self.back_btn)
        
        # Page Title
        title = QLabel("Resume Parsing & AI Analysis")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)
        
        # Split Panels
        panels = QHBoxLayout()
        
        # Left Panel: Extracted Details
        left_panel = QVBoxLayout()
        left_title = QLabel("Structured Info")
        left_title.setObjectName("PanelSubTitle")
        left_panel.addWidget(left_title)
        
        self.details_browser = QTextBrowser()
        self.details_browser.setPlaceholderText("Parsed structural fields will appear here.")
        left_panel.addWidget(self.details_browser)
        panels.addLayout(left_panel, stretch=1)
        
        # Right Panel: AI Analytics Insights
        right_panel = QVBoxLayout()
        right_title = QLabel("AI Career Insights")
        right_title.setObjectName("PanelSubTitle")
        right_panel.addWidget(right_title)
        
        self.insights_browser = QTextBrowser()
        self.insights_browser.setPlaceholderText("AI Analyzer insights, gap alerts, and strengths will appear here.")
        right_panel.addWidget(self.insights_browser)
        panels.addLayout(right_panel, stretch=1)
        
        layout.addLayout(panels)
        
        # Quick-start interview route
        self.quick_start_btn = QPushButton("Start Interview Customization with this Profile")
        self.quick_start_btn.clicked.connect(self.start_interview_clicked.emit)
        layout.addWidget(self.quick_start_btn)
        
        self.setLayout(layout)

    def display_parsed_profile(self, details_html: str, insights_html: str) -> None:
        """Loads processed content fields into display browser panels."""
        self.details_browser.setHtml(details_html)
        self.insights_browser.setHtml(insights_html)
