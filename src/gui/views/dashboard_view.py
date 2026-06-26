"""
Dashboard View
Responsibility: Acts as the primary candidate lobby.
Displays welcome profiles, active target Job Role dropdown selectors,
last uploaded resume file details, AI parsed summaries, session stats,
skills mastery feedback, and a table of past interview reports.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox,
    QTextBrowser, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import pyqtSignal, Qt

class DashboardView(QWidget):
    """User homepage view showing resume overview, target role, stats, skills, and past sessions."""
    upload_clicked = pyqtSignal()
    start_interview_clicked = pyqtSignal()
    quick_start_clicked = pyqtSignal()
    view_analytics_clicked = pyqtSignal()
    settings_clicked = pyqtSignal()
    logout_clicked = pyqtSignal()
    
    # Report action signals
    view_report_clicked = pyqtSignal(int)
    export_pdf_clicked = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Assembles responsive dashboard columns."""
        main_layout = QHBoxLayout()
        
        # LEFT COLUMN: Nav Sidebar & Quick Controls (Width stretch 1)
        sidebar = QVBoxLayout()
        sidebar.setContentsMargins(10, 10, 10, 10)
        
        self.welcome_label = QLabel("Welcome Candidate!")
        self.welcome_label.setObjectName("SidebarWelcome")
        self.welcome_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #818cf8; margin-bottom: 20px;")
        sidebar.addWidget(self.welcome_label)
        
        sidebar.addWidget(QLabel("Target Job Role:"))
        self.role_select = QComboBox()
        self.role_select.setObjectName("DashboardRoleSelector")
        sidebar.addWidget(self.role_select)
        
        sidebar.addSpacing(15)
        
        self.upload_nav_btn = QPushButton("Upload New Resume")
        self.upload_nav_btn.clicked.connect(self.upload_clicked.emit)
        sidebar.addWidget(self.upload_nav_btn)
        
        self.interview_nav_btn = QPushButton("Start Mock Interview")
        self.interview_nav_btn.setObjectName("PrimaryActionButton")
        self.interview_nav_btn.clicked.connect(self.start_interview_clicked.emit)
        sidebar.addWidget(self.interview_nav_btn)
        
        self.quick_start_btn = QPushButton("Quick Start Interview")
        self.quick_start_btn.setObjectName("PrimaryActionButton")
        self.quick_start_btn.setStyleSheet("background-color: #10b981; color: white; font-weight: bold;")
        self.quick_start_btn.clicked.connect(self.quick_start_clicked.emit)
        sidebar.addWidget(self.quick_start_btn)
        
        self.analytics_nav_btn = QPushButton("Analytics & Trends")
        self.analytics_nav_btn.clicked.connect(self.view_analytics_clicked.emit)
        sidebar.addWidget(self.analytics_nav_btn)
        
        self.settings_nav_btn = QPushButton("System Settings")
        self.settings_nav_btn.clicked.connect(self.settings_clicked.emit)
        sidebar.addWidget(self.settings_nav_btn)
        
        sidebar.addStretch()
        
        self.logout_btn = QPushButton("Sign Out")
        self.logout_btn.setObjectName("LogoutButton")
        self.logout_btn.clicked.connect(self.logout_clicked.emit)
        sidebar.addWidget(self.logout_btn)
        
        main_layout.addLayout(sidebar, stretch=1)
        
        # RIGHT COLUMN: Stats cards, Resume summaries, Skills Mastery, and Past Reports (Width stretch 3)
        center_feed = QVBoxLayout()
        center_feed.setSpacing(12)
        
        # 1. Horizontal Stats Row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)
        
        # Total Interviews Card
        self.total_card = QGroupBox("Total Interviews")
        total_card_layout = QVBoxLayout()
        self.total_val = QLabel("0")
        self.total_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.total_val.setStyleSheet("font-size: 22px; font-weight: bold; color: #6366f1; padding: 2px;")
        total_card_layout.addWidget(self.total_val)
        self.total_card.setLayout(total_card_layout)
        stats_layout.addWidget(self.total_card)
        
        # Average Score Card
        self.avg_card = QGroupBox("Average Score")
        avg_card_layout = QVBoxLayout()
        self.avg_val = QLabel("0.0")
        self.avg_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avg_val.setStyleSheet("font-size: 22px; font-weight: bold; color: #10b981; padding: 2px;")
        avg_card_layout.addWidget(self.avg_val)
        self.avg_card.setLayout(avg_card_layout)
        stats_layout.addWidget(self.avg_card)
        
        # Best Score Card
        self.best_card = QGroupBox("Best Score")
        best_card_layout = QVBoxLayout()
        self.best_val = QLabel("0.0")
        self.best_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.best_val.setStyleSheet("font-size: 22px; font-weight: bold; color: #f59e0b; padding: 2px;")
        best_card_layout.addWidget(self.best_val)
        self.best_card.setLayout(best_card_layout)
        stats_layout.addWidget(self.best_card)
        
        center_feed.addLayout(stats_layout)
        
        # 2. Middle Row: Resume Profile AND Skills Mastery
        middle_layout = QHBoxLayout()
        middle_layout.setSpacing(12)
        
        # Resume Profile Card Group Box
        self.profile_box = QGroupBox("Active Candidate Resume Profile")
        profile_layout = QVBoxLayout()
        
        # Resume file status bar
        self.file_status_bar = QHBoxLayout()
        self.filename_label = QLabel("No active resume uploaded.")
        self.filename_label.setStyleSheet("font-weight: bold; color: #e2e8f0;")
        self.file_status_bar.addWidget(self.filename_label)
        
        self.date_label = QLabel("")
        self.date_label.setStyleSheet("color: #94a3b8;")
        self.file_status_bar.addWidget(self.date_label, alignment=Qt.AlignmentFlag.AlignRight)
        profile_layout.addLayout(self.file_status_bar)
        
        # HTML Browser for parsed overview summaries
        self.summary_browser = QTextBrowser()
        self.summary_browser.setPlaceholderText("Upload a resume to begin! Dot-AI will parse your background details and show your profile summary here.")
        profile_layout.addWidget(self.summary_browser)
        
        # Direct Upload Card overlay when empty
        self.upload_card_widget = QWidget()
        card_layout = QVBoxLayout()
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.card_info = QLabel("No resume has been uploaded yet.\nClick below to upload and parse your skills profile.")
        self.card_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.card_info.setStyleSheet("color: #94a3b8; font-size: 13px; margin-bottom: 10px;")
        card_layout.addWidget(self.card_info)
        
        self.card_upload_btn = QPushButton("Upload Resume PDF/DOCX")
        self.card_upload_btn.setObjectName("PrimaryActionButton")
        self.card_upload_btn.clicked.connect(self.upload_clicked.emit)
        card_layout.addWidget(self.card_upload_btn)
        self.upload_card_widget.setLayout(card_layout)
        
        profile_layout.addWidget(self.upload_card_widget)
        self.profile_box.setLayout(profile_layout)
        middle_layout.addWidget(self.profile_box, stretch=3)
        
        # Skills Mastery Card Group Box
        self.skills_box = QGroupBox("Skills Mastery & Gaps")
        skills_layout = QVBoxLayout()
        self.skills_browser = QTextBrowser()
        self.skills_browser.setPlaceholderText("Upload a resume to see detected conceptual strengths and skill gaps.")
        skills_layout.addWidget(self.skills_browser)
        self.skills_box.setLayout(skills_layout)
        middle_layout.addWidget(self.skills_box, stretch=2)
        
        center_feed.addLayout(middle_layout, stretch=3)
        
        # 3. Bottom Row: Past Reports Table
        self.reports_box = QGroupBox("Recent Interviews & Performance Reports")
        reports_layout = QVBoxLayout()
        
        self.reports_table = QTableWidget()
        self.reports_table.setColumnCount(4)
        self.reports_table.setHorizontalHeaderLabels(["Date", "Job Role", "Score", "Actions"])
        self.reports_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.reports_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.reports_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.reports_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.reports_table.setStyleSheet("background-color: #0f172a; color: #f8fafc;")
        
        # Placeholder when no sessions
        self.no_reports_label = QLabel("No sessions completed yet. Start an interview to see reports here.")
        self.no_reports_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.no_reports_label.setStyleSheet("color: #94a3b8; font-style: italic;")
        
        reports_layout.addWidget(self.reports_table)
        reports_layout.addWidget(self.no_reports_label)
        self.no_reports_label.hide()
        
        self.reports_box.setLayout(reports_layout)
        center_feed.addWidget(self.reports_box, stretch=2)
        
        main_layout.addLayout(center_feed, stretch=3)
        
        self.setLayout(main_layout)

    def set_user_details(self, email: str) -> None:
        """Sets the welcome label email string."""
        self.welcome_label.setText(f"Welcome,\n{email}")

    def populate_roles(self, roles_list: list) -> None:
        """Populates the dashboard's target job role combobox dropdown selector."""
        self.role_select.clear()
        for role_id, title in roles_list:
            self.role_select.addItem(title, userData=role_id)

    def show_resume_profile(self, filename: str, upload_date: str, summary_html: str, skills_html: str = "") -> None:
        """Updates summary browsers and displays profile layouts."""
        self.upload_card_widget.hide()
        self.summary_browser.show()
        
        self.filename_label.setText(f"Active Resume: {filename}")
        self.date_label.setText(f"Uploaded: {upload_date}")
        self.summary_browser.setHtml(summary_html)
        if skills_html:
            self.skills_browser.setHtml(skills_html)

    def show_empty_profile(self) -> None:
        """Hides summary browser and displays upload recommendation alerts."""
        self.summary_browser.hide()
        self.upload_card_widget.show()
        self.skills_browser.clear()
        
        self.filename_label.setText("No active resume uploaded.")
        self.date_label.setText("")

    def update_stats(self, total: int, best: float, avg: float) -> None:
        """Updates the dashboard metrics displays."""
        self.total_val.setText(str(total))
        self.best_val.setText(f"{best:.1f}")
        self.avg_val.setText(f"{avg:.1f}")

    def update_recent_sessions(self, sessions: list) -> None:
        """Populates the past reports table list."""
        self.reports_table.setRowCount(0)
        if not sessions:
            self.reports_table.hide()
            self.no_reports_label.show()
            return
            
        self.reports_table.show()
        self.no_reports_label.hide()
        
        self.reports_table.setRowCount(len(sessions))
        # Keep references to actions widgets to avoid garbage collection issues
        self._action_widgets = []
        
        for row, session in enumerate(sessions):
            # Column 0: Date
            date_item = QTableWidgetItem(session.get("date", ""))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.reports_table.setItem(row, 0, date_item)
            
            # Column 1: Job Role
            role_item = QTableWidgetItem(session.get("role_title", ""))
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.reports_table.setItem(row, 1, role_item)
            
            # Column 2: Score
            score_val = session.get("overall_score", 0.0)
            score_item = QTableWidgetItem(f"{score_val:.1f} / 10.0")
            score_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.reports_table.setItem(row, 2, score_item)
            
            # Column 3: Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(4, 2, 4, 2)
            actions_layout.setSpacing(8)
            
            view_btn = QPushButton("View Result")
            view_btn.setStyleSheet("padding: 3px 8px; font-size: 11px; background-color: #475569; color: white;")
            session_id = session.get("session_id")
            view_btn.clicked.connect(lambda checked, s_id=session_id: self.view_report_clicked.emit(s_id))
            
            export_btn = QPushButton("Export PDF")
            export_btn.setStyleSheet("padding: 3px 8px; font-size: 11px; background-color: #6366f1; color: white;")
            export_btn.clicked.connect(lambda checked, s_id=session_id: self.export_pdf_clicked.emit(s_id))
            
            actions_layout.addWidget(view_btn)
            actions_layout.addWidget(export_btn)
            actions_widget.setLayout(actions_layout)
            
            self.reports_table.setCellWidget(row, 3, actions_widget)
            self._action_widgets.append(actions_widget)
