"""
Interview Result View
Responsibility: Displays overall score averages, qualitative feedback summaries,
and a question-by-question breakdown of answers versus ideal responses.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextBrowser, QScrollArea
from PyQt6.QtCore import pyqtSignal, Qt

class InterviewResultView(QWidget):
    """View showing final results, average rubric scores, and question breakdown."""
    dashboard_clicked = pyqtSignal()
    start_new_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up setup forms."""
        layout = QVBoxLayout()
        
        # Navigation header
        self.back_btn = QPushButton("← Back to Dashboard")
        self.back_btn.setObjectName("NavBack")
        self.back_btn.clicked.connect(self.dashboard_clicked.emit)
        layout.addWidget(self.back_btn)
        
        # Title
        title = QLabel("Interview Session Results")
        title.setObjectName("SectionTitle")
        layout.addWidget(title)
        
        # Main results panel (Scrollable)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(20)
        
        # 1. Summary Header Card (Composite Score and Metadata)
        self.summary_box = QTextBrowser()
        self.summary_box.setMinimumHeight(180)
        self.summary_box.setMaximumHeight(280)
        scroll_layout.addWidget(self.summary_box)
        
        # 2. Detailed Q&A Review List
        scroll_layout.addWidget(QLabel("Question-by-Question Detailed Review:"))
        self.breakdown_box = QTextBrowser()
        self.breakdown_box.setMinimumHeight(350)
        scroll_layout.addWidget(self.breakdown_box)
        
        self.scroll_area.setWidget(scroll_content)
        layout.addWidget(self.scroll_area)
        
        # Action controls footer
        footer_layout = QHBoxLayout()
        
        self.export_btn = QPushButton("Export Report")
        self.export_btn.clicked.connect(self._on_export_clicked)
        footer_layout.addWidget(self.export_btn)
        
        self.new_btn = QPushButton("Start New Interview")
        self.new_btn.setObjectName("PrimaryActionButton")
        self.new_btn.clicked.connect(self.start_new_clicked.emit)
        footer_layout.addWidget(self.new_btn)
        
        layout.addLayout(footer_layout)
        
        # Status/placeholder notification label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #eab308; font-weight: bold;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)

    def display_results(
        self,
        role_title: str,
        difficulty: str,
        interview_type: str,
        overall_score: float,
        overall_feedback: str,
        questions_details: list
    ) -> None:
        """Populates the result statistics and generated questions review details."""
        self.status_label.setText("")
        
        # 1. Set summary header HTML with visual composite scores
        summary_html = f"""
        <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4; padding: 10px;">
            <table width="100%" cellpadding="5">
                <tr>
                    <td valign="top" width="70%">
                        <h2 style="color: #ffffff; margin-top: 0;">{role_title} Mock Interview</h2>
                        <p style="margin: 5px 0;"><b>Type:</b> {interview_type} &nbsp;|&nbsp; <b>Difficulty:</b> {difficulty}</p>
                        <p style="margin: 5px 0;"><b>Status:</b> <span style="color: #22c55e; font-weight: bold;">Completed</span></p>
                    </td>
                    <td align="center" valign="middle" style="background-color: #1e293b; border-radius: 8px; padding: 15px;">
                        <span style="font-size: 14px; color: #818cf8; font-weight: bold; text-transform: uppercase;">Composite Score</span><br/>
                        <span style="font-size: 36px; color: #6366f1; font-weight: bold;">{overall_score:.1f}</span>
                        <span style="font-size: 16px; color: #94a3b8;">/ 10</span>
                    </td>
                </tr>
            </table>
            <hr style="border: 0; border-top: 1px solid #334155; margin: 15px 0;" />
            <div style="background-color: #0f172a; padding: 10px; border-radius: 6px; border: 1px solid #1e293b;">
                <h3 style="color: #818cf8; margin-top: 0; margin-bottom: 5px;">Coaching Summary</h3>
                <p style="margin: 0; white-space: pre-wrap; font-size: 13px;">{overall_feedback}</p>
            </div>
        </div>
        """
        self.summary_box.setHtml(summary_html)
        
        # 2. Build detailed question list breakdown HTML
        breakdown_html = """
        <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4; padding: 10px;">
        """
        
        for idx, item in enumerate(questions_details, start=1):
            q_text = item.get("question")
            ans_text = item.get("answer")
            scores = item.get("scores", {})
            strengths = item.get("strengths", [])
            weaknesses = item.get("weaknesses", [])
            gaps = item.get("gaps", [])
            ideal = item.get("ideal")
            cat = item.get("category", "TECHNICAL")
            
            # Formatting rubrics
            tech_val = scores.get("technical", 0.0)
            comm_val = scores.get("communication", 0.0)
            comp_val = scores.get("completeness", 0.0)
            rel_val = scores.get("relevance", 0.0)
            conf_val = scores.get("confidence", 0.0)
            ovr_val = scores.get("overall", tech_val)
            
            # Determine color code based on score
            score_color = "#ef4444" # red < 5
            if ovr_val >= 8.0:
                score_color = "#22c55e" # green
            elif ovr_val >= 5.0:
                score_color = "#eab308" # yellow
                
            breakdown_html += f"""
            <div style="background-color: #1e293b; border-radius: 8px; border: 1px solid #334155; padding: 15px; margin-bottom: 15px;">
                <table width="100%" cellpadding="2">
                    <tr>
                        <td valign="top">
                            <span style="font-size: 12px; font-weight: bold; background-color: #4f46e5; color: #ffffff; padding: 2px 6px; border-radius: 4px; text-transform: uppercase;">
                                Q{idx} &nbsp;|&nbsp; {cat}
                            </span>
                        </td>
                        <td align="right" valign="top">
                            <span style="font-weight: bold; color: {score_color}; font-size: 14px;">Score: {ovr_val:.1f} / 10</span>
                        </td>
                    </tr>
                </table>
                
                <h4 style="color: #ffffff; margin-top: 10px; margin-bottom: 5px;">Question:</h4>
                <p style="margin: 0 0 10px 0; color: #cbd5e1;">{q_text}</p>
                
                <h4 style="color: #ffffff; margin-top: 5px; margin-bottom: 5px;">Your Answer:</h4>
                <p style="margin: 0 0 10px 0; font-style: italic; color: #94a3b8; background-color: #0f172a; padding: 8px; border-radius: 4px;">
                    "{ans_text or 'No response submitted.'}"
                </p>
                
                <table width="100%" cellpadding="3" style="background-color: #0f172a; border-radius: 4px; margin-bottom: 10px; font-size: 11px;">
                    <tr>
                        <td align="center"><b>Technical Accuracy:</b> {tech_val:.1f}/10</td>
                        <td align="center"><b>Communication:</b> {comm_val:.1f}/10</td>
                        <td align="center"><b>Completeness:</b> {comp_val:.1f}/10</td>
                        <td align="center"><b>Relevance:</b> {rel_val:.1f}/10</td>
                        <td align="center"><b>Confidence:</b> {conf_val:.1f}/10</td>
                    </tr>
                </table>
            """
            
            # List strengths/weaknesses if they exist
            if strengths:
                breakdown_html += f"""
                <h5 style="color: #22c55e; margin: 5px 0 2px 0;">Strengths:</h5>
                <ul style="margin: 0 0 10px 0; padding-left: 20px;">
                    {"".join(f"<li>{s}</li>" for s in strengths)}
                </ul>
                """
            if weaknesses:
                breakdown_html += f"""
                <h5 style="color: #ef4444; margin: 5px 0 2px 0;">Areas for Improvement:</h5>
                <ul style="margin: 0 0 10px 0; padding-left: 20px;">
                    {"".join(f"<li>{w}</li>" for w in weaknesses)}
                </ul>
                """
                
            if ideal:
                breakdown_html += f"""
                <h5 style="color: #818cf8; margin: 5px 0 2px 0;">AI Suggested Ideal Answer:</h5>
                <p style="margin: 0; color: #cbd5e1; background-color: #111827; padding: 8px; border-radius: 4px; font-size: 12px;">
                    {ideal}
                </p>
                """
                
            breakdown_html += "</div>"
            
        breakdown_html += "</div>"
        self.breakdown_box.setHtml(breakdown_html)

    def _on_export_clicked(self) -> None:
        """Displays status feedback for export option placeholder."""
        self.status_label.setText("PDF/HTML Report Exporting is a Phase 4 feature.")
