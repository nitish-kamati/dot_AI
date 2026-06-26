"""
Analytics View
Responsibility: Renders user interview metrics over time.
Embeds Matplotlib trend graphs and triggers PDF/JSON exports.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextBrowser, QGroupBox
from PyQt6.QtCore import pyqtSignal
from src.gui.widgets.chart_widget import ChartWidget

class AnalyticsView(QWidget):
    """Detailed performance metrics and scoring graphs screen view."""
    back_clicked = pyqtSignal()
    export_pdf_clicked = pyqtSignal()
    export_json_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up graphs and text browsers."""
        layout = QVBoxLayout()
        
        # Navigation header
        header = QHBoxLayout()
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        header.addWidget(self.back_btn)
        
        header.addStretch()
        
        self.pdf_btn = QPushButton("Export PDF Report")
        self.pdf_btn.clicked.connect(self.export_pdf_clicked.emit)
        header.addWidget(self.pdf_btn)
        
        self.json_btn = QPushButton("Export JSON Data")
        self.json_btn.clicked.connect(self.export_json_clicked.emit)
        header.addWidget(self.json_btn)
        
        layout.addLayout(header)
        
        # Split layout: Charts on left, text feedback details on right
        main_content = QHBoxLayout()
        
        # Chart Panel
        chart_box = QGroupBox("Performance Trends")
        chart_layout = QVBoxLayout()
        self.chart_widget = ChartWidget()
        chart_layout.addWidget(self.chart_widget)
        chart_box.setLayout(chart_layout)
        main_content.addWidget(chart_box, stretch=3)
        
        # Text details Panel
        details_box = QGroupBox("AI Qualitative Summary")
        details_layout = QVBoxLayout()
        self.feedback_browser = QTextBrowser()
        self.feedback_browser.setPlaceholderText("Detailed score breakdowns and recommendations will appear here.")
        details_layout.addWidget(self.feedback_browser)
        details_box.setLayout(details_layout)
        main_content.addWidget(details_box, stretch=2)
        
        layout.addLayout(main_content)
        
        # Export status label
        self.export_status = QLabel("")
        layout.addWidget(self.export_status)
        
        self.setLayout(layout)

    def load_session_analytics(self, feedback_html: str, scores_dataset: list) -> None:
        """Loads textual evaluations and triggers rendering of Matplotlib trends."""
        self.feedback_browser.setHtml(feedback_html)
        self.chart_widget.plot_trends(scores_dataset)

    def show_export_result(self, success: bool, message: str) -> None:
        """Sets status label info upon report export operations completion."""
        self.export_status.setText(message)
        if success:
            self.export_status.setStyleSheet("color: #22c55e;")
        else:
            self.export_status.setStyleSheet("color: #ef4444;")
