"""
Resume Repository
Responsibility: CRUD database operations and queries for Resumes and ParsedResumeData models.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.resume import Resume, ParsedResumeData
from src.repositories.base_repository import BaseRepository

class ResumeRepository(BaseRepository[Resume]):
    """Data access repository for uploaded resumes and extracted JSON structures."""
    
    def __init__(self):
        super().__init__(Resume)

    def get_by_user_id(self, db: Session, user_id: int) -> List[Resume]:
        """Fetch all resumes uploaded by a specific user."""
        return db.query(Resume).filter(Resume.user_id == user_id).all()

    def get_parsed_data(self, db: Session, resume_id: int) -> Optional[ParsedResumeData]:
        """Get the parsed, structured JSON details corresponding to a resume ID."""
        return db.query(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id).first()

    def save_parsed_data(self, db: Session, parsed_data: ParsedResumeData) -> ParsedResumeData:
        """Create or update parsed resume data."""
        db.add(parsed_data)
        db.flush()
        return parsed_data
