"""
Mock Interview View
Responsibility: active interview interface featuring dialogue displays,
response inputs, live evaluation results, and round navigation controls.
Includes voice recording interface when voice_mode is active.
"""
import os
import logging
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextBrowser, QTextEdit
from PyQt6.QtCore import pyqtSignal, Qt
from src.gui.widgets.audio_recorder_widget import AudioRecorderWidget

logger = logging.getLogger(__name__)

class InterviewScreen(QWidget):
    """The active mock interview view room."""
    submit_response = pyqtSignal(str)  # Emits candidate answer string
    skip_question = pyqtSignal()
    next_question = pyqtSignal()
    finish_interview = pyqtSignal()
    quit_session = pyqtSignal()
    
    # Audio recorder signals for integration
    start_recording_requested = pyqtSignal(str)
    stop_recording_requested = pyqtSignal()
    cancel_recording_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.voice_mode = False
        self.init_ui()

    def init_ui(self) -> None:
        """Draws the mock workspace elements."""
        layout = QVBoxLayout()
        
        # Round Header
        header = QHBoxLayout()
        self.round_label = QLabel("Question 1 of 5")
        self.round_label.setObjectName("RoundLabel")
        header.addWidget(self.round_label)
        
        header.addStretch()
        
        self.quit_btn = QPushButton("Abort Session")
        self.quit_btn.setObjectName("QuitButton")
        self.quit_btn.clicked.connect(self.quit_session.emit)
        header.addWidget(self.quit_btn)
        
        layout.addLayout(header)
        
        # Sub-header for metadata details
        meta_layout = QHBoxLayout()
        self.category_label = QLabel("Category: TECHNICAL")
        self.category_label.setStyleSheet("color: #818cf8; font-weight: bold;")
        self.difficulty_label = QLabel("Difficulty: MEDIUM")
        self.difficulty_label.setStyleSheet("color: #eab308; font-weight: bold;")
        meta_layout.addWidget(self.category_label)
        meta_layout.addStretch()
        meta_layout.addWidget(self.difficulty_label)
        layout.addLayout(meta_layout)
        
        # Active Question Display Pane
        self.question_box = QTextBrowser()
        self.question_box.setPlaceholderText("Question text will appear here...")
        self.question_box.setObjectName("ActiveQuestionDisplay")
        layout.addWidget(self.question_box, stretch=2)
        
        # Audio Recorder Widget (Shown only in Voice Mode when recording)
        self.audio_recorder_widget = AudioRecorderWidget()
        self.audio_recorder_widget.hide()
        layout.addWidget(self.audio_recorder_widget)
        
        # Voice Buttons Row
        self.voice_controls_layout = QHBoxLayout()
        self.start_rec_btn = QPushButton("🎙️ Start Recording")
        self.start_rec_btn.setObjectName("PrimaryActionButton")
        self.start_rec_btn.setStyleSheet("background-color: #6366f1; color: white;")
        self.start_rec_btn.clicked.connect(self._on_start_rec_clicked)
        
        self.stop_rec_btn = QPushButton("🛑 Stop Recording")
        self.stop_rec_btn.setStyleSheet("background-color: #ef4444; color: white;")
        self.stop_rec_btn.clicked.connect(self._on_stop_rec_clicked)
        self.stop_rec_btn.hide()
        
        self.cancel_rec_btn = QPushButton("❌ Cancel/Retry")
        self.cancel_rec_btn.setStyleSheet("background-color: #475569; color: white;")
        self.cancel_rec_btn.clicked.connect(self._on_cancel_rec_clicked)
        self.cancel_rec_btn.hide()
        
        self.voice_controls_layout.addWidget(self.start_rec_btn)
        self.voice_controls_layout.addWidget(self.stop_rec_btn)
        self.voice_controls_layout.addWidget(self.cancel_rec_btn)
        layout.addLayout(self.voice_controls_layout)
        
        # Answer Input Box
        self.answer_text_input = QTextEdit()
        self.answer_text_input.setPlaceholderText("Type your answer response here...")
        layout.addWidget(self.answer_text_input, stretch=2)
        
        # AI Feedback Display Pane (shown after submission)
        self.feedback_box = QTextBrowser()
        self.feedback_box.setObjectName("AIFeedbackDisplay")
        self.feedback_box.setPlaceholderText("AI grading feedback will be displayed here...")
        self.feedback_box.hide()
        layout.addWidget(self.feedback_box, stretch=3)
        
        # Audio status / timer indicators
        self.timer_label = QLabel("Time limit: 60s")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_label.hide() # Hide by default
        layout.addWidget(self.timer_label)
        
        # Action controls row
        self.actions_layout = QHBoxLayout()
        
        self.skip_btn = QPushButton("Skip Question")
        self.skip_btn.setStyleSheet("background-color: #475569;")
        self.skip_btn.clicked.connect(self.skip_question.emit)
        self.actions_layout.addWidget(self.skip_btn)
        
        self.submit_btn = QPushButton("Submit Response")
        self.submit_btn.setObjectName("PrimaryActionButton")
        self.submit_btn.clicked.connect(self._on_submit_clicked)
        self.actions_layout.addWidget(self.submit_btn)
        
        self.next_btn = QPushButton("Next Question")
        self.next_btn.setObjectName("PrimaryActionButton")
        self.next_btn.clicked.connect(self.next_question.emit)
        self.next_btn.hide()
        self.actions_layout.addWidget(self.next_btn)
        
        self.finish_btn = QPushButton("Finish Interview")
        self.finish_btn.setStyleSheet("background-color: #b91c1c;")
        self.finish_btn.clicked.connect(self.finish_interview.emit)
        self.actions_layout.addWidget(self.finish_btn)
        
        layout.addLayout(self.actions_layout)
        
        # Loader / transcribing status label
        self.loader_label = QLabel("")
        self.loader_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loader_label.setObjectName("LoadingStatus")
        layout.addWidget(self.loader_label)
        
        self.setLayout(layout)

    def set_config(self, voice_mode: bool, time_limit_sec: int) -> None:
        """Applies configuration choices for input controls."""
        self.voice_mode = voice_mode
        self.timer_label.setText(f"Time limit: {time_limit_sec}s")
        if self.voice_mode:
            self.answer_text_input.setPlaceholderText("Your recorded speech transcription will appear here. Feel free to edit or refine it before submitting.")
            self.start_rec_btn.show()
            self.stop_rec_btn.hide()
            self.cancel_rec_btn.hide()
            self.audio_recorder_widget.hide()
        else:
            self.answer_text_input.setPlaceholderText("Type your answer response here...")
            self.start_rec_btn.hide()
            self.stop_rec_btn.hide()
            self.cancel_rec_btn.hide()
            self.audio_recorder_widget.hide()

    def display_question(self, text: str, round_num: int, total_rounds: int, category: str, difficulty: str) -> None:
        """Sets the active question metadata, question text, and resets form inputs."""
        self.question_box.setText(text)
        self.round_label.setText(f"Question {round_num} of {total_rounds}")
        self.category_label.setText(f"Category: {category}")
        self.difficulty_label.setText(f"Difficulty: {difficulty}")
        
        # Clear inputs
        self.answer_text_input.clear()
        self.answer_text_input.show()
        self.answer_text_input.setEnabled(True)
        
        # Hide feedback
        self.feedback_box.clear()
        self.feedback_box.hide()
        
        # Reset buttons state (State A)
        self.submit_btn.show()
        self.submit_btn.setEnabled(True)
        self.skip_btn.show()
        self.skip_btn.setEnabled(True)
        self.next_btn.hide()
        self.finish_btn.show()
        self.finish_btn.setEnabled(True)
        
        if self.voice_mode:
            self.start_rec_btn.show()
            self.start_rec_btn.setEnabled(True)
            self.stop_rec_btn.hide()
            self.cancel_rec_btn.hide()
            self.audio_recorder_widget.hide()
            
        self.loader_label.setText("")

    def show_loading(self, text: str) -> None:
        """Displays status feedback and disables buttons during evaluation."""
        self.loader_label.setText(text)
        if text:
            # Disable actions (State B)
            self.submit_btn.setEnabled(False)
            self.skip_btn.setEnabled(False)
            self.next_btn.setEnabled(False)
            self.finish_btn.setEnabled(False)
            self.answer_text_input.setEnabled(False)
            if self.voice_mode:
                self.start_rec_btn.setEnabled(False)
        else:
            self.submit_btn.setEnabled(True)
            self.skip_btn.setEnabled(True)
            self.finish_btn.setEnabled(True)
            self.answer_text_input.setEnabled(True)
            if self.voice_mode:
                self.start_rec_btn.setEnabled(True)

    def display_evaluation_feedback(self, feedback_html: str, is_last: bool) -> None:
        """Displays grading results and enables the Next/Finish navigation button."""
        self.loader_label.setText("")
        self.answer_text_input.hide()
        
        self.feedback_box.setHtml(feedback_html)
        self.feedback_box.show()
        
        # Hide submission and voice buttons (State C)
        self.submit_btn.hide()
        self.skip_btn.hide()
        if self.voice_mode:
            self.start_rec_btn.hide()
            self.stop_rec_btn.hide()
            self.cancel_rec_btn.hide()
            self.audio_recorder_widget.hide()
        
        if is_last:
            self.next_btn.setText("View Final Results")
        else:
            self.next_btn.setText("Next Question")
            
        self.next_btn.show()
        self.next_btn.setEnabled(True)
        self.finish_btn.show()
        self.finish_btn.setEnabled(True)

    def _on_start_rec_clicked(self) -> None:
        """Starts mic recording updates and emits start recording request signal."""
        self.start_rec_btn.hide()
        self.stop_rec_btn.show()
        self.stop_rec_btn.setEnabled(True)
        self.cancel_rec_btn.show()
        self.cancel_rec_btn.setEnabled(True)
        
        self.audio_recorder_widget.show()
        self.audio_recorder_widget.start_widget()
        
        self.submit_btn.setEnabled(False)
        self.skip_btn.setEnabled(False)
        self.finish_btn.setEnabled(False)
        
        wav_path = os.path.join("storage", "temp_voice.wav")
        self.start_recording_requested.emit(wav_path)

    def _on_stop_rec_clicked(self) -> None:
        """Stops recorder animation and emits stop recording signal."""
        self.audio_recorder_widget.stop_widget()
        self.audio_recorder_widget.hide()
        
        self.start_rec_btn.show()
        self.start_rec_btn.setEnabled(True)
        self.stop_rec_btn.hide()
        self.cancel_rec_btn.hide()
        
        self.submit_btn.setEnabled(True)
        self.skip_btn.setEnabled(True)
        self.finish_btn.setEnabled(True)
        
        self.stop_recording_requested.emit()

    def _on_cancel_rec_clicked(self) -> None:
        """Cancels active recorder without saving and resets layout state."""
        self.audio_recorder_widget.stop_widget()
        self.audio_recorder_widget.hide()
        
        self.start_rec_btn.show()
        self.start_rec_btn.setEnabled(True)
        self.stop_rec_btn.hide()
        self.cancel_rec_btn.hide()
        
        self.submit_btn.setEnabled(True)
        self.skip_btn.setEnabled(True)
        self.finish_btn.setEnabled(True)
        
        self.cancel_recording_requested.emit()

    def _on_submit_clicked(self) -> None:
        """Emits the typed response string if not empty."""
        text = self.answer_text_input.toPlainText().strip()
        if not text:
            self.loader_label.setText("Answer cannot be empty. Please enter a response or click Skip.")
            self.loader_label.setStyleSheet("color: #ef4444;")
            return
        self.submit_response.emit(text)
