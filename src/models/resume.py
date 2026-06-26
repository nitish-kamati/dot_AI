"""
Resume and ParsedResumeData Database Models
Responsibility: Defines tables storing uploaded resumes and the structured data extracted by the AI Engine.
"""
from datetime import datetime
from typing import Any, Optional
from sqlalchemy import String, Integer, DateTime, ForeignKey, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

class Resume(Base):
    """Represents a resume document uploaded by a user."""
    __tablename__ = "resumes"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    upload_timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="resumes")
    parsed_data: Mapped[Optional["ParsedResumeData"]] = relationship(
        "ParsedResumeData", back_populates="resume", cascade="all, delete-orphan", uselist=False
    )
    sessions: Mapped[list["InterviewSession"]] = relationship("InterviewSession", back_populates="resume")

    def __repr__(self) -> str:
        return f"<Resume(id={self.id}, filename='{self.filename}', uploaded={self.upload_timestamp})>"

class ParsedResumeData(Base):
    """Structured contents extracted from an uploaded resume via AI Engine."""
    __tablename__ = "parsed_resume_data"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    resume_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    email: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    
    # JSON columns auto-serialized by SQLAlchemy
    skills: Mapped[Optional[list[str]]] = mapped_column(JSON)
    programming_languages: Mapped[Optional[list[str]]] = mapped_column(JSON)
    frameworks: Mapped[Optional[list[str]]] = mapped_column(JSON)
    tools: Mapped[Optional[list[str]]] = mapped_column(JSON)
    education: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON)
    experience: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON)
    certifications: Mapped[Optional[list[str]]] = mapped_column(JSON)
    projects: Mapped[Optional[list[str]]] = mapped_column(JSON)
    achievements: Mapped[Optional[list[str]]] = mapped_column(JSON)
    
    # AI Analysis columns
    strong_skills: Mapped[Optional[list[str]]] = mapped_column(JSON)
    weak_areas: Mapped[Optional[list[str]]] = mapped_column(JSON)
    missing_skills: Mapped[Optional[list[str]]] = mapped_column(JSON)
    resume_summary: Mapped[Optional[str]] = mapped_column(Text)
    candidate_profile: Mapped[Optional[str]] = mapped_column(Text)
    technical_domain: Mapped[Optional[str]] = mapped_column(String(100))
    experience_level: Mapped[Optional[str]] = mapped_column(String(50))
    
    raw_extracted_text: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    resume: Mapped["Resume"] = relationship("Resume", back_populates="parsed_data")

    def __repr__(self) -> str:
        return f"<ParsedResumeData(id={self.id}, resume_id={self.resume_id}, full_name='{self.full_name}', domain='{self.technical_domain}')>"
