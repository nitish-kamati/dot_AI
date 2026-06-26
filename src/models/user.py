"""
User and Settings Database Models
Responsibility: Defines users schema and application configuration preferences.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.base import Base

class User(Base):
    """Represents a registered user of the application."""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    settings: Mapped[Optional["Settings"]] = relationship(
        "Settings", back_populates="user", cascade="all, delete-orphan", uselist=False
    )
    resumes: Mapped[list["Resume"]] = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    sessions: Mapped[list["InterviewSession"]] = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}')>"

class Settings(Base):
    """Holds system preferences and options for a specific User."""
    __tablename__ = "settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    llm_model_name: Mapped[str] = mapped_column(String(100), default="gemini-2.5-flash")
    local_llm_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    local_llm_port: Mapped[int] = mapped_column(Integer, default=11434)
    whisper_model_size: Mapped[str] = mapped_column(String(50), default="base")
    theme: Mapped[str] = mapped_column(String(20), default="dark")
    default_difficulty: Mapped[str] = mapped_column(String(20), default="MEDIUM")
    default_interview_mode: Mapped[str] = mapped_column(String(50), default="TECHNICAL")
    default_question_count: Mapped[int] = mapped_column(Integer, default=5)
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="settings")

    def __repr__(self) -> str:
        return f"<Settings(id={self.id}, user_id={self.user_id}, theme='{self.theme}')>"
