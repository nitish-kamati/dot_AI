"""
Analytics Service Tests
Responsibility: Verifies average score computations, trends compilations,
and ReportLab PDF generation capabilities.
"""
import os
import pytest
from src.services.analytics_service import AnalyticsService
from src.repositories.interview_repository import InterviewRepository
from src.repositories.feedback_repository import FeedbackRepository
from src.models.user import User
from src.models.resume import Resume
from src.models.interview import JobRole, InterviewSession, Question, Answer
from src.models.feedback import Feedback

class MockDatabaseManager:
    def __init__(self, session):
        self.session = session
    def get_session(self):
        return self.session

def test_analytics_service_metrics(test_db, monkeypatch):
    mock_db = MockDatabaseManager(test_db)
    monkeypatch.setattr("src.services.analytics_service.DatabaseManager", lambda: mock_db)
    
    # 1. Seed database
    user = User(email="analytics@test.com", password_hash="hash")
    test_db.add(user)
    test_db.flush()
    
    resume = Resume(user_id=user.id, filename="resume.pdf", file_path="sandbox/resume.pdf")
    test_db.add(resume)
    test_db.flush()
    
    job_role = JobRole(title="Software Engineer", base_description="Description")
    test_db.add(job_role)
    test_db.flush()
    
    # Create a completed session
    session = InterviewSession(
        user_id=user.id,
        resume_id=resume.id,
        job_role_id=job_role.id,
        difficulty="MEDIUM",
        interview_type="TECHNICAL",
        total_questions=2,
        status="COMPLETED",
        overall_score=8.5,
        overall_feedback="Excellent interview"
    )
    test_db.add(session)
    test_db.flush()
    
    # Create questions and answers with feedbacks
    q1 = Question(session_id=session.id, question_text="What is virtual memory?", question_category="TECHNICAL", round_number=1)
    q2 = Question(session_id=session.id, question_text="What is encapsulation?", question_category="TECHNICAL", round_number=2)
    test_db.add(q1)
    test_db.add(q2)
    test_db.flush()
    
    a1 = Answer(question_id=q1.id, response_text="Answer 1", response_duration_sec=30)
    a2 = Answer(question_id=q2.id, response_text="Answer 2", response_duration_sec=40)
    test_db.add(a1)
    test_db.add(a2)
    test_db.flush()
    
    f1 = Feedback(
        answer_id=a1.id,
        technical_score=8.0,
        communication_score=9.0,
        completeness_score=7.0,
        relevance_score=8.0,
        confidence_score=9.0,
        strengths=["Good syntax"],
        weaknesses=["None"]
    )
    f2 = Feedback(
        answer_id=a2.id,
        technical_score=9.0,
        communication_score=8.0,
        completeness_score=9.0,
        relevance_score=9.0,
        confidence_score=8.0,
        strengths=["Good analogies"],
        weaknesses=["Minor delay"]
    )
    test_db.add(f1)
    test_db.add(f2)
    test_db.flush()
    test_db.commit()
    
    # 2. Instantiate repository and services
    interview_repo = InterviewRepository()
    feedback_repo = FeedbackRepository()
    analytics_service = AnalyticsService(interview_repo, feedback_repo)
    
    # 3. Test trend analytics compilation
    trends = analytics_service.get_progress_trends(user.id)
    assert len(trends) == 1
    assert trends[0]["overall_score"] == 8.5
    assert trends[0]["technical_score"] == 8.5 # (8.0 + 9.0) / 2
    assert trends[0]["communication_score"] == 8.5 # (9.0 + 8.0) / 2
    assert trends[0]["confidence_score"] == 8.5 # (9.0 + 8.0) / 2
    
    # 4. Test session details analytics average
    metrics = analytics_service.get_session_analytics(session.id)
    assert metrics["overall_score"] == 8.5
    assert metrics["technical_score"] == 8.5
    assert metrics["communication_score"] == 8.5
    assert metrics["completeness_score"] == 8.0 # (7.0 + 9.0) / 2
    assert metrics["relevance_score"] == 8.5 # (8.0 + 9.0) / 2
    assert metrics["confidence_score"] == 8.5
    
    # 5. Test PDF report generation
    pdf_path = "storage/test_reports/test_report.pdf"
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
        
    success = analytics_service.export_session_pdf(session.id, pdf_path)
    assert success is True
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 0
    
    # Cleanup pdf
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
