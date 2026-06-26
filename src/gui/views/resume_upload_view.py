"""
Resume Upload View
Responsibility: File picker screen for uploading PDF or DOCX resume documents.
Displays file ingestion progress and validation status errors.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog
from PyQt6.QtCore import pyqtSignal

class ResumeUploadView(QWidget):
    """Resume intake view containing file Dialog triggers and upload progress indicators."""
    file_selected = pyqtSignal(str) # Emits absolute file path
    back_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.selected_path = ""
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up document upload views layouts."""
        layout = QVBoxLayout()
        
        # Navigation header
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(self.back_btn)
        
        layout.addStretch()
        
        # Page Title
        title = QLabel("Ingest Resume")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)
        
        # Upload instructions
        self.info_label = QLabel("Upload a professional resume in PDF or DOCX format. Dot-AI will parse your skills to customize mock questions.")
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)
        
        # Selected file name label
        self.file_label = QLabel("No file selected.")
        self.file_label.setObjectName("FilePathLabel")
        layout.addWidget(self.file_label)
        
        # File selector trigger button
        self.select_btn = QPushButton("Choose File")
        self.select_btn.clicked.connect(self._on_select_clicked)
        layout.addWidget(self.select_btn)
        
        # Parse execute trigger button
        self.parse_btn = QPushButton("Upload and Process Resume")
        self.parse_btn.setEnabled(False)
        self.parse_btn.clicked.connect(self._on_parse_clicked)
        layout.addWidget(self.parse_btn)
        
        # Ingestion progression/error logs
        self.status_label = QLabel("")
        self.status_label.setObjectName("StatusLabel")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        self.setLayout(layout)

    def _on_select_clicked(self) -> None:
        """Opens standard OS file browser to select a PDF or DOCX."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Resume Document", "", "Documents (*.pdf *.docx)"
        )
        if file_path:
            self.selected_path = file_path
            self.file_label.setText(f"Selected: {os.path.basename(file_path)}")
            self.parse_btn.setEnabled(True)
            self.status_label.setText("")

    def _on_parse_clicked(self) -> None:
        """Emits selected path for extraction triggers."""
        if self.selected_path:
            self.file_selected.emit(self.selected_path)

    def show_parsing_status(self, is_parsing: bool, message: str = "") -> None:
        """Toggles status labels during background operations."""
        if is_parsing:
            self.status_label.setText("Reading text and analyzing skills profile (using Gemini API)... Please wait.")
            self.parse_btn.setEnabled(False)
            self.select_btn.setEnabled(False)
        else:
            self.status_label.setText(message)
            self.parse_btn.setEnabled(True)
            self.select_btn.setEnabled(True)
            
# Helper imports inside view
import os
