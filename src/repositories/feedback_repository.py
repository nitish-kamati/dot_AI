"""
Feedback Repository
Responsibility: CRUD database operations and queries for Feedback and PerformanceMetrics models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.feedback import Feedback, PerformanceMetrics
from src.repositories.base_repository import BaseRepository

class FeedbackRepository(BaseRepository[Feedback]):
    """Data access repository for answer feedback objects and session-level analytical scores."""
    
    def __init__(self):
        super().__init__(Feedback)

    def get_by_answer_id(self, db: Session, answer_id: int) -> Optional[Feedback]:
        """Fetch the evaluation score matrix and suggestions corresponding to an answer."""
        return db.query(Feedback).filter(Feedback.answer_id == answer_id).first()

    def get_metrics_by_session(self, db: Session, session_id: int) -> List[PerformanceMetrics]:
        """Retrieve topic-wise proficiency metrics saved for a specific session."""
        return db.query(PerformanceMetrics).filter(PerformanceMetrics.session_id == session_id).all()

    def save_metric(self, db: Session, metric: PerformanceMetrics) -> PerformanceMetrics:
        """Store a topic-level metric in the database session."""
        db.add(metric)
        db.flush()
        return metric
