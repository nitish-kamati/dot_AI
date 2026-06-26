"""
Resume Service
Responsibility: Directs resume copy routing, parsing execution, and caching.
Coordinates parsing entities from local documents and caching them in database tables.
"""
import os
import logging
from typing import List, Optional
from database.connection import DatabaseManager
from src.models.resume import Resume, ParsedResumeData
from src.repositories.resume_repository import ResumeRepository
from src.utils.file_helper import FileHelper
from src.utils.session_manager import SessionState
from src.ai.client_factory import AIClientFactory
from src.ai.response_validator import JSONResponseValidator
from src.ai.parser import ResumeParser
from src.ai.analyzer import ResumeAnalyzer

logger = logging.getLogger(__name__)

class ResumeService:
    """Manages file storage, parsed entity mapping, and LLM summary generation triggers."""
    
    def __init__(self, resume_repo: ResumeRepository):
        self.resume_repo = resume_repo
        
        # Instantiate AI components directly for local service coordination
        self.llm_client = AIClientFactory.get_client()
        self.validator = JSONResponseValidator()
        self.parser = ResumeParser(self.llm_client, self.validator)
        self.analyzer = ResumeAnalyzer(self.llm_client, self.validator)

    def upload_and_parse_resume(self, user_id: int, original_file_path: str) -> Optional[Resume]:
        """
        1. Validates file extension (.pdf, .docx).
        2. Ingests and extracts plain text.
        3. Copies original file to storage/resumes sandbox safely.
        4. Calls LLM Parser to structure fields.
        5. Calls LLM Analyzer to generate insights.
        6. Saves Resume and ParsedResumeData records in DB.
        """
        logger.info(f"Uploading and parsing resume for user {user_id} from {original_file_path}")
        
        if not original_file_path or not os.path.exists(original_file_path):
            raise FileNotFoundError("Selected resume file does not exist.")
            
        # 1. Validate file extension
        _, ext = os.path.splitext(original_file_path.lower())
        if ext not in [".pdf", ".docx"]:
            raise ValueError("Unsupported file format. Please upload a PDF or DOCX file.")
            
        # 2. Extract raw text
        raw_text = ""
        if ext == ".pdf":
            raw_text = FileHelper.extract_text_from_pdf(original_file_path)
        else:
            raw_text = FileHelper.extract_text_from_docx(original_file_path)
            
        raw_text_clean = raw_text.strip()
        if not raw_text_clean:
            raise ValueError("The uploaded resume file contains no readable text content.")
            
        # 3. Copy file to sandbox safely
        dest_dir = "storage/resumes"
        saved_file_path = FileHelper.copy_file_to_sandbox(original_file_path, dest_dir)
        filename = os.path.basename(saved_file_path)
        
        db = DatabaseManager().get_session()
        try:
            # 4. Call AI Resume Parser (transfers raw text to structured dictionary)
            logger.info("Triggering LLM resume text parsing...")
            parsed_dict = self.parser.parse_resume_text(raw_text_clean)
            
            # 5. Call AI Resume Analyzer (transfers structured dict to analysis dictionary)
            logger.info("Triggering LLM resume analysis and gap checks...")
            analysis_dict = self.analyzer.analyze_resume_gaps(parsed_dict)
            
            # 6. Save Resume and ParsedResumeData records
            new_resume = Resume(
                user_id=user_id,
                filename=filename,
                file_path=saved_file_path
            )
            self.resume_repo.save(db, new_resume)
            
            # Instantiate parsed data mapped to resume
            parsed_data = ParsedResumeData(
                resume_id=new_resume.id,
                full_name=parsed_dict.get("full_name"),
                email=parsed_dict.get("email"),
                phone=parsed_dict.get("phone"),
                skills=parsed_dict.get("skills"),
                programming_languages=parsed_dict.get("programming_languages"),
                frameworks=parsed_dict.get("frameworks"),
                tools=parsed_dict.get("tools"),
                education=parsed_dict.get("education"),
                experience=parsed_dict.get("experience"),
                certifications=parsed_dict.get("certifications"),
                projects=parsed_dict.get("projects"),
                achievements=parsed_dict.get("achievements"),
                
                # Analysis fields
                strong_skills=analysis_dict.get("strong_skills"),
                weak_areas=analysis_dict.get("weak_areas"),
                missing_skills=analysis_dict.get("missing_skills"),
                resume_summary=analysis_dict.get("resume_summary"),
                candidate_profile=analysis_dict.get("candidate_profile"),
                technical_domain=analysis_dict.get("technical_domain"),
                experience_level=analysis_dict.get("experience_level"),
                
                raw_extracted_text=raw_text_clean
            )
            self.resume_repo.save_parsed_data(db, parsed_data)
            
            # Commit the transaction
            db.commit()
            
            # Cache active resume ID in SessionState
            SessionState().active_resume_id = new_resume.id
            
            logger.info(f"Successfully processed and saved resume ID {new_resume.id} for user {user_id}")
            return new_resume
        except Exception as e:
            db.rollback()
            # Clean up copied file if database write failed
            if os.path.exists(saved_file_path):
                try:
                    os.remove(saved_file_path)
                except Exception:
                    pass
            logger.error(f"Error in upload_and_parse_resume service execution: {e}")
            raise e

    def get_resumes_by_user(self, user_id: int) -> List[Resume]:
        """Retrieves list of resumes uploaded by the user."""
        db = DatabaseManager().get_session()
        try:
            return self.resume_repo.get_by_user_id(db, user_id)
        except Exception as e:
            logger.error(f"Error fetching resumes for user {user_id}: {e}")
            return []

    def get_parsed_data(self, resume_id: int) -> Optional[ParsedResumeData]:
        """Retrieves structured parsed content corresponding to a resume."""
        db = DatabaseManager().get_session()
        try:
            return self.resume_repo.get_parsed_data(db, resume_id)
        except Exception as e:
            logger.error(f"Error fetching parsed resume data for resume {resume_id}: {e}")
            return None
