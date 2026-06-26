"""
Interview Service Tests
Responsibility: Verifies interview session setup, AI question synthesis routing,
answer logs, AI evaluation pipelines, and final feedback summaries compile math.
"""
import pytest
import json
from src.services.interview_service import InterviewService
from src.repositories.interview_repository import InterviewRepository
from src.repositories.feedback_repository import FeedbackRepository
from src.models.user import User
from src.models.resume import Resume, ParsedResumeData
from src.models.interview import JobRole, InterviewSession, Question, Answer
from src.models.feedback import Feedback
from src.ai.client_factory import LLMClient
from src.utils.session_manager import SessionState

# Mock DatabaseManager for testing
class MockDatabaseManager:
    def __init__(self, session):
        self.session = session
    def get_session(self):
        return self.session

# Mock LLM Client returning JSON payloads matching prompt schemas
class MockLLMClient(LLMClient):
    def __init__(self):
        self.call_count = 0

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        self.call_count += 1
        
        # Check system prompt keywords to return the correct mock JSON
        if "technical_score" in system_prompt:
            return json.dumps({
                "technical_score": 8.5,
                "communication_score": 9.0,
                "completeness_score": 8.0,
                "relevance_score": 9.5,
                "confidence_score": 8.5,
                "overall_score": 8.7,
                "strengths": ["Clear explanation of signals and slots", "Used good design layout details"],
                "weaknesses": ["Missed detailing thread pool constraints"],
                "missing_concepts": ["QThreadPool", "QRunnable"],
                "improvement_suggestions": "Try detailing background threads worker patterns.",
                "ideal_answer": "An ideal answer would detail QStackedWidget and custom worker threads.",
                "examples_used": ["Dot-AI Coach application project"]
            })
        elif "overall_feedback" in system_prompt:
            return json.dumps({
                "overall_feedback": "Excellent performance overall.",
                "strengths": ["Strong coding concepts", "Clear articulation"],
                "weaknesses": ["Some minor concurrency gaps"],
                "improvement_suggestions": "Practice threading workflows."
            })
        else:
            return json.dumps({
                "question_text": "Describe your experience with PyQt6 architecture.",
                "category": "TECHNICAL"
            })


def test_interview_workflow_pipeline(test_db, monkeypatch):
    """Conducts a full workflow test: start session -> get question -> record answer -> evaluate -> end session."""
    # 1. Setup Database fixtures
    mock_db = MockDatabaseManager(test_db)
    monkeypatch.setattr("src.services.interview_service.DatabaseManager", lambda: mock_db)
    
    # Mock LLM API
    mock_client = MockLLMClient()
    monkeypatch.setattr("src.services.interview_service.AIClientFactory.get_client", lambda: mock_client)
    
    # 2. Seed database records
    user = User(email="candidate@test.com", password_hash="hash")
    test_db.add(user)
    test_db.flush()
    
    resume = Resume(user_id=user.id, filename="resume.pdf", file_path="sandbox/resume.pdf")
    test_db.add(resume)
    test_db.flush()
    
    parsed = ParsedResumeData(
        resume_id=resume.id,
        full_name="John Candidate",
        email="candidate@test.com",
        skills=["Python", "Qt"],
        strong_skills=["Python OOP"],
        weak_areas=["Threading"],
        candidate_profile="Software developer profile summary."
    )
    test_db.add(parsed)
    
    job_role = JobRole(title="Software Engineer", base_description="General software development description.", required_skills=["Python", "SQL"])
    test_db.add(job_role)
    test_db.flush()
    test_db.commit()
    
    # Instantiate Service
    interview_repo = InterviewRepository()
    feedback_repo = FeedbackRepository()
    service = InterviewService(interview_repo, feedback_repo)
    
    # 3. Start Session
    session = service.start_session(
        user_id=user.id,
        resume_id=resume.id,
        job_role_id=job_role.id,
        difficulty="MEDIUM",
        interview_type="TECHNICAL",
        total_questions=3,
        voice_mode=False,
        time_limit_sec=60
    )
    
    assert session is not None
    assert session.status == "IN_PROGRESS"
    assert session.total_questions == 3
    
    # 4. Generate first question
    q1 = service.get_next_question(session.id)
    assert q1 is not None
    assert q1.round_number == 1
    assert q1.question_category == "TECHNICAL"
    assert q1.question_text == "Describe your experience with PyQt6 architecture."
    
    # 5. Record candidate response
    ans1 = service.record_and_evaluate_answer(q1.id, "I have built custom PyQt widgets with signal/slot layout mappings.", duration_sec=15)
    assert ans1 is not None
    assert ans1.response_text == "I have built custom PyQt widgets with signal/slot layout mappings."
    
    # 6. Evaluate response
    fb1 = service.evaluate_answer_ai(ans1.id)
    assert fb1 is not None
    assert fb1.technical_score == 8.5
    assert fb1.communication_score == 9.0
    
    # 7. Conclude Session
    completed_session = service.end_session(session.id)
    assert completed_session is not None
    assert completed_session.status == "COMPLETED"
    assert completed_session.overall_score == 8.7
    assert "Overall Performance Assessment:" in completed_session.overall_feedback
