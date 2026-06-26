from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from src.models.base import Base

class JobRole(Base):
    __tablename__ = "job_roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), unique=True, nullable=False, index=True)
    department = Column(String(100))
    base_description = Column(Text, nullable=False)
    required_skills = Column(Text)  # JSON list of strings

    # Relationships
    sessions = relationship("InterviewSession", back_populates="job_role")

    def __repr__(self) -> str:
        return f"<JobRole(id={self.id}, title='{self.title}')>"
