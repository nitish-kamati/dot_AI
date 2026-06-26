"""
Interview Controller
Responsibility: Drives active mock interview dialogue cycles.
Runs AI question gen and evaluations on background QThreads.
Handles audio transcription workers.
"""
import logging
from typing import Optional
from PyQt6.QtCore import QObject, QThread, pyqtSignal
from src.services.interview_service import InterviewService

logger = logging.getLogger(__name__)

class QuestionGenWorker(QThread):
    """Background thread worker synthesizing next question via Gemini."""
    finished = pyqtSignal(bool, int, str, str, int)  # Success, question_id, question_text, category, round_number

    def __init__(self, interview_service: InterviewService, session_id: int):
        super().__init__()
        self.interview_service = interview_service
        self.session_id = session_id

    def run(self) -> None:
        logger.info("Question generation thread worker started.")
        try:
            q = self.interview_service.get_next_question(self.session_id)
            if q:
                self.finished.emit(True, q.id, q.question_text, q.question_category, q.round_number)
            else:
                self.finished.emit(False, 0, "Could not generate or retrieve question.", "", 0)
        except Exception as e:
            logger.error(f"Error in question generation thread: {e}")
            self.finished.emit(False, 0, str(e), "", 0)


class AnswerEvalWorker(QThread):
    """Background thread worker to evaluate the answer."""
    finished = pyqtSignal(bool, str)  # Success, feedback_html

    def __init__(
        self, interview_service: InterviewService, question_id: int,
        response_text: str, duration_sec: int
    ):
        super().__init__()
        self.interview_service = interview_service
        self.question_id = question_id
        self.response_text = response_text
        self.duration_sec = duration_sec

    def run(self) -> None:
        logger.info("Answer evaluation thread worker started.")
        try:
            # 1. Store answer
            ans = self.interview_service.record_and_evaluate_answer(
                self.question_id, self.response_text, None, self.duration_sec
            )
            if ans:
                # 2. Trigger evaluation
                feedback = self.interview_service.evaluate_answer_ai(ans.id)
                if feedback:
                    # Compile HTML feedback
                    feedback_html = f"""
                    <div style="font-family: 'Segoe UI', Arial; color: #e2e8f0; line-height: 1.4; padding: 5px;">
                        <h3 style="color: #22c55e; margin-top: 0; margin-bottom: 10px;">AI Evaluation Received</h3>
                        
                        <table width="100%" cellpadding="6" style="background-color: #0f172a; border-radius: 6px; border: 1px solid #334155; margin-bottom: 15px;">
                            <tr align="center">
                                <td><b>Technical</b><br/><span style="color: #818cf8; font-size: 14px; font-weight: bold;">{feedback.technical_score:.1f}/10</span></td>
                                <td><b>Comm.</b><br/><span style="color: #818cf8; font-size: 14px; font-weight: bold;">{feedback.communication_score:.1f}/10</span></td>
                                <td><b>Completeness</b><br/><span style="color: #818cf8; font-size: 14px; font-weight: bold;">{feedback.completeness_score:.1f}/10</span></td>
                                <td><b>Relevance</b><br/><span style="color: #818cf8; font-size: 14px; font-weight: bold;">{feedback.relevance_score:.1f}/10</span></td>
                                <td><b>Confidence</b><br/><span style="color: #818cf8; font-size: 14px; font-weight: bold;">{feedback.confidence_score:.1f}/10</span></td>
                            </tr>
                        </table>
                        
                        <h4 style="color: #22c55e; margin-bottom: 5px; margin-top: 10px;">Key Strengths:</h4>
                        <ul style="padding-left: 20px; margin-top: 5px; margin-bottom: 10px;">
                            {"".join(f"<li>{s}</li>" for s in (feedback.strengths or [])) if feedback.strengths else "<li>None highlighted.</li>"}
                        </ul>
                        
                        <h4 style="color: #ef4444; margin-bottom: 5px; margin-top: 10px;">Areas for Improvement:</h4>
                        <ul style="padding-left: 20px; margin-top: 5px; margin-bottom: 10px;">
                            {"".join(f"<li>{w}</li>" for w in (feedback.weaknesses or [])) if feedback.weaknesses else "<li>None highlighted.</li>"}
                        </ul>
                        
                        <h4 style="color: #eab308; margin-bottom: 5px; margin-top: 10px;">Suggestions:</h4>
                        <p style="margin-top: 5px; margin-bottom: 10px; color: #cbd5e1;">{feedback.improvement_suggestions or "N/A"}</p>
                        
                        <h4 style="color: #6366f1; margin-bottom: 5px; margin-top: 10px;">Suggested Ideal Response:</h4>
                        <p style="background-color: #0f172a; padding: 10px; border-radius: 4px; font-style: italic; color: #cbd5e1; margin-top: 5px; margin-bottom: 0; border: 1px solid #1e293b;">
                            "{feedback.ideal_answer or 'N/A'}"
                        </p>
                    </div>
                    """
                    self.finished.emit(True, feedback_html)
                    return
            self.finished.emit(False, "Could not complete answer evaluation.")
        except Exception as e:
            logger.error(f"Error in answer evaluation thread: {e}")
            self.finished.emit(False, f"<span style='color: #ef4444;'>Evaluation Error: {e}</span>")


class EndSessionWorker(QThread):
    """Background thread worker to wrap up session metrics and synthesize reports."""
    finished = pyqtSignal(bool, dict)

    def __init__(self, interview_service: InterviewService, session_id: int):
        super().__init__()
        self.interview_service = interview_service
        self.session_id = session_id

    def run(self) -> None:
        logger.info("Ending session thread worker started.")
        try:
            session = self.interview_service.end_session(self.session_id)
            if session:
                # Eager load questions list
                questions_details = []
                for q in session.questions:
                    questions_details.append({
                        "question": q.question_text,
                        "answer": q.answer.response_text if q.answer else "",
                        "category": q.question_category,
                        "scores": {
                            "technical": q.answer.feedback.technical_score if q.answer and q.answer.feedback else 0.0,
                            "communication": q.answer.feedback.communication_score if q.answer and q.answer.feedback else 0.0,
                            "completeness": q.answer.feedback.completeness_score if q.answer and q.answer.feedback else 0.0,
                            "relevance": q.answer.feedback.relevance_score if q.answer and q.answer.feedback else 0.0,
                            "confidence": q.answer.feedback.confidence_score if q.answer and q.answer.feedback else 0.0,
                            "overall": q.answer.feedback.technical_score if q.answer and q.answer.feedback else 0.0
                        },
                        "strengths": q.answer.feedback.strengths if q.answer and q.answer.feedback else [],
                        "weaknesses": q.answer.feedback.weaknesses if q.answer and q.answer.feedback else [],
                        "ideal": q.answer.feedback.ideal_answer if q.answer and q.answer.feedback else ""
                    })
                
                results_dict = {
                    "role_title": session.job_role.title,
                    "difficulty": session.difficulty,
                    "interview_type": session.interview_type,
                    "overall_score": session.overall_score or 0.0,
                    "overall_feedback": session.overall_feedback or "Completed.",
                    "questions_details": questions_details
                }
                self.finished.emit(True, results_dict)
            else:
                self.finished.emit(False, {})
        except Exception as e:
            logger.error(f"Error concluding mock session: {e}")
            self.finished.emit(False, {})


class TranscriptionWorker(QThread):
    """Background thread worker transcribing WAV audio to text via local Whisper."""
    finished = pyqtSignal(bool, str)

    def __init__(self, audio_file_path: str, model_size: str = "base"):
        super().__init__()
        self.audio_file_path = audio_file_path
        self.model_size = model_size

    def run(self) -> None:
        logger.info(f"Transcription worker started. File: {self.audio_file_path}, Model size: {self.model_size}")
        try:
            from src.speech.transcriber import SpeechTranscriber, LocalWhisperStrategy, MockTranscriberStrategy, HAS_WHISPER
            if HAS_WHISPER:
                strategy = LocalWhisperStrategy(model_size=self.model_size)
            else:
                logger.warning("Whisper is not installed. Falling back to Mock Transcription strategy.")
                strategy = MockTranscriberStrategy()
                
            transcriber = SpeechTranscriber(strategy)
            text = transcriber.transcribe(self.audio_file_path)
            self.finished.emit(True, text)
        except Exception as e:
            logger.error(f"Error in transcription worker: {e}")
            self.finished.emit(False, str(e))


class InterviewController(QObject):
    """Controls interview views, recording states, and thread worker lifecycles."""
    question_ready = pyqtSignal(bool, int, str, str, int)  # success, question_id, question_text, category, round_number
    eval_ready = pyqtSignal(bool, str)                     # success, feedback_html
    session_ended = pyqtSignal(bool, dict)                 # success, results_dict
    loading_started = pyqtSignal(str)

    def __init__(self, interview_service: InterviewService):
        super().__init__()
        self.interview_service = interview_service
        self._q_worker = None
        self._a_worker = None
        self._end_worker = None

    def trigger_next_question(self, session_id: int) -> None:
        """Launches background question synthesis thread."""
        logger.info(f"Triggering next question for session: {session_id}")
        self.loading_started.emit("Generating next question...")
        
        self._q_worker = QuestionGenWorker(self.interview_service, session_id)
        self._q_worker.finished.connect(self._on_question_ready)
        self._q_worker.start()

    def submit_user_response(self, question_id: int, text: str, duration: int = 0) -> None:
        """Launches background evaluation thread."""
        logger.info(f"Submitting response for question id: {question_id}")
        self.loading_started.emit("Evaluating answer...")
        
        self._a_worker = AnswerEvalWorker(self.interview_service, question_id, text, duration)
        self._a_worker.finished.connect(self._on_eval_ready)
        self._a_worker.start()

    def conclude_session(self, session_id: int) -> None:
        """Launches background thread to summarize full session."""
        logger.info(f"Ending session id: {session_id}")
        self.loading_started.emit("Concluding session and generating report...")
        
        self._end_worker = EndSessionWorker(self.interview_service, session_id)
        self._end_worker.finished.connect(self._on_session_ended)
        self._end_worker.start()

    def _on_question_ready(self, success: bool, q_id: int, question_text: str, category: str, round_num: int) -> None:
        """Handles question worker completion."""
        self.question_ready.emit(success, q_id, question_text, category, round_num)

    def _on_eval_ready(self, success: bool, feedback_html: str) -> None:
        """Handles answer evaluation worker completion."""
        self.eval_ready.emit(success, feedback_html)

    def _on_session_ended(self, success: bool, results_dict: dict) -> None:
        """Handles session finish worker completion."""
        self.session_ended.emit(success, results_dict)
