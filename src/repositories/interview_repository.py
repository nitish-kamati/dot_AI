"""
Interview Repository
Responsibility: CRUD database operations and queries for JobRole, InterviewSession, Question, and Answer models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.interview import JobRole, InterviewSession, Question, Answer
from src.repositories.base_repository import BaseRepository

class InterviewRepository(BaseRepository[InterviewSession]):
    """Data access repository for mock sessions, configurations, questions, and answers."""
    
    def __init__(self):
        super().__init__(InterviewSession)

    # JobRole CRUD
    def get_all_job_roles(self, db: Session) -> List[JobRole]:
        """Fetch all predefined or custom job roles."""
        return db.query(JobRole).all()

    def get_job_role_by_id(self, db: Session, job_role_id: int) -> Optional[JobRole]:
        """Retrieve a specific job role description by ID."""
        return db.get(JobRole, job_role_id)

    def get_job_role_by_title(self, db: Session, title: str) -> Optional[JobRole]:
        """Find a job role by its title string."""
        return db.query(JobRole).filter(JobRole.title == title).first()

    def save_job_role(self, db: Session, job_role: JobRole) -> JobRole:
        """Create or update a job role in the database."""
        db.add(job_role)
        db.flush()
        return job_role

    # Session CRUD
    def get_by_user_id(self, db: Session, user_id: int) -> List[InterviewSession]:
        """Fetch all interview sessions conducted by a specific user."""
        return db.query(InterviewSession).filter(InterviewSession.user_id == user_id).all()

    def get_session_details(self, db: Session, session_id: int) -> Optional[InterviewSession]:
        """Fetch a specific interview session and eager load questions, answers, and feedbacks."""
        from sqlalchemy.orm import joinedload
        return (
            db.query(InterviewSession)
            .options(
                joinedload(InterviewSession.questions)
                .joinedload(Question.answer)
                .joinedload(Answer.feedback)
            )
            .filter(InterviewSession.id == session_id)
            .first()
        )

    # Question CRUD
    def get_questions_by_session(self, db: Session, session_id: int) -> List[Question]:
        """Get all generated questions associated with a session."""
        return db.query(Question).filter(Question.session_id == session_id).order_by(Question.round_number).all()

    def save_question(self, db: Session, question: Question) -> Question:
        """Save a new question asked in a mock interview."""
        db.add(question)
        db.flush()
        return question

    # Answer CRUD
    def get_answer_by_question(self, db: Session, question_id: int) -> Optional[Answer]:
        """Retrieve the answer recorded for a specific question."""
        return db.query(Answer).filter(Answer.question_id == question_id).first()

    def save_answer(self, db: Session, answer: Answer) -> Answer:
        """Store the transcript response and audio path for an answer."""
        db.add(answer)
        db.flush()
        return answer
