"""
Resume Parser Module
Responsibility: Transforms unstructured raw resume string text into a normalized, structured JSON structure.
Extracts contact details, skills, experience arrays, projects, and education logs using the LLM Client.
"""
import logging
from typing import Dict, Any
from src.ai.client_factory import LLMClient
from src.ai.response_validator import JSONResponseValidator
from src.prompts.resume_prompt import get_resume_parse_prompt

logger = logging.getLogger("ai")

class ResumeParser:
    """Invokes LLM prompts to dissect and parse resumes into fields."""
    
    EXPECTED_SCHEMA = {
        "full_name": str,
        "email": str,
        "phone": str,
        "skills": list,
        "programming_languages": list,
        "frameworks": list,
        "tools": list,
        "education": list,
        "experience": list,
        "projects": list,
        "certifications": list,
        "achievements": list
    }
    
    def __init__(self, llm_client: LLMClient, validator: JSONResponseValidator):
        self.llm_client = llm_client
        self.validator = validator

    def parse_resume_text(self, raw_text: str) -> Dict[str, Any]:
        """
        Submits raw_text and parsing schemas to the LLM client.
        Enforces strict structural rules, validates response, and retries once if invalid.
        """
        logger.info("Executing resume text structural parsing...")
        
        system_prompt, user_prompt = get_resume_parse_prompt(raw_text)
        
        # First attempt
        try:
            logger.info("Parsing resume - Attempt 1")
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
        except Exception as e:
            logger.warning(f"Attempt 1 parsing failed with error: {e}")
            
        # Retry once
        logger.info("Parsing validation failed or errored. Retrying parsing once (Attempt 2)...")
        try:
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
            else:
                raise ValueError("JSON validation failed on retry.")
        except Exception as e:
            logger.error(f"Resume parsing completely failed: {e}")
            raise ValueError(f"Failed to parse resume text. System error: {e}")
