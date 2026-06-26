"""
Resume Service Tests
Responsibility: Verifies text extraction, LLM parsing/analysis delegation,
schema validation compliance, and database persistence coordinates.
"""
import pytest
import os
import json
from src.services.resume_service import ResumeService
from src.repositories.resume_repository import ResumeRepository
from src.utils.session_manager import SessionState
from src.ai.client_factory import LLMClient

# Mock database session manager wrapper
class MockDatabaseManager:
    def __init__(self, session):
        self.session = session
    def get_session(self):
        return self.session

# Mock LLM Client returning valid JSON responses matching schemas
class MockLLMClient(LLMClient):
    def __init__(self):
        self.call_count = 0

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        self.call_count += 1
        
        # Decide based on prompt context (Parsing vs Analysis)
        if "ATS" in system_prompt or "full_name" in system_prompt:
            # Return valid parser JSON payload
            return json.dumps({
                "full_name": "John Doe",
                "email": "john.doe@gmail.com",
                "phone": "555-0199",
                "skills": ["Python", "SQL", "PyQt"],
                "programming_languages": ["Python", "SQL"],
                "frameworks": ["PyQt", "SQLAlchemy"],
                "tools": ["Git", "Docker"],
                "education": [
                    {
                        "institution": "State University",
                        "degree": "B.S. Computer Science",
                        "start_year": "2020",
                        "end_year": "2024"
                    }
                ],
                "experience": [
                    {
                        "company": "Tech Solutions LLC",
                        "role": "Python Developer Intern",
                        "description": "Created desktop automation scripts.",
                        "start_date": "2023-05",
                        "end_date": "2023-08"
                    }
                ],
                "projects": ["Dot-AI Coach Project"],
                "certifications": ["AWS Certified Cloud Practitioner"],
                "achievements": ["Graduated Cum Laude"]
            })
        else:
            # Return valid analyzer JSON payload
            return json.dumps({
                "strong_skills": ["Python", "SQL"],
                "weak_areas": ["Docker deployment"],
                "missing_skills": ["AWS Architecting"],
                "resume_summary": "CS graduate with python desktop skills.",
                "candidate_profile": "Entry level backend and desktop script developer.",
                "technical_domain": "Backend Development",
                "experience_level": "Junior"
            })


def test_resume_upload_and_parse(test_db, monkeypatch, tmp_path):
    """Verifies that a resume is ingested, parsed via LLM, and cached in database tables."""
    # 1. Setup mock sandbox environments
    mock_db = MockDatabaseManager(test_db)
    monkeypatch.setattr("src.services.resume_service.DatabaseManager", lambda: mock_db)
    
    mock_client = MockLLMClient()
    monkeypatch.setattr("src.services.resume_service.AIClientFactory.get_client", lambda: mock_client)
    
    # Mock file readers and copy sandbox methods
    monkeypatch.setattr("src.services.resume_service.FileHelper.extract_text_from_pdf", lambda path: "Mock PDF raw text")
    monkeypatch.setattr("src.services.resume_service.FileHelper.extract_text_from_docx", lambda path: "Mock DOCX raw text")
    
    # Create temp files to read
    dummy_file = tmp_path / "resume.pdf"
    dummy_file.write_text("dummy")
    
    # Mock file copy to output path
    monkeypatch.setattr(
        "src.services.resume_service.FileHelper.copy_file_to_sandbox", 
        lambda src, dest: str(tmp_path / os.path.basename(src))
    )
    
    # Initialize service
    resume_repo = ResumeRepository()
    resume_service = ResumeService(resume_repo)
    
    # 2. Run service upload and parsing
    from src.models.user import User
    test_user = User(email="resume_test@dotai.com", password_hash="hashedpwd")
    test_db.add(test_user)
    test_db.commit()
    user_id = test_user.id
    
    SessionState().current_user = None
    SessionState().active_resume_id = None
    
    resume = resume_service.upload_and_parse_resume(user_id, str(dummy_file))
    
    # 3. Assertions on metadata cache
    assert resume is not None
    assert resume.id is not None
    assert resume.user_id == user_id
    assert resume.filename == "resume.pdf"
    
    # Assert parsed JSON database records
    parsed_data = resume_service.get_parsed_data(resume.id)
    assert parsed_data is not None
    assert parsed_data.full_name == "John Doe"
    assert parsed_data.email == "john.doe@gmail.com"
    assert parsed_data.technical_domain == "Backend Development"
    assert parsed_data.experience_level == "Junior"
    assert "Python" in parsed_data.skills
    assert "Graduated Cum Laude" in parsed_data.achievements
    assert "Docker deployment" in parsed_data.weak_areas
    
    # Verify cached session states
    assert SessionState().active_resume_id == resume.id
    
    # 4. Check that lists can be retrieved successfully
    all_resumes = resume_service.get_resumes_by_user(user_id)
    assert len(all_resumes) == 1
    assert all_resumes[0].id == resume.id
