"""
Resume Analyzer Module
Responsibility: Analyzes structured resume fields to compute conceptual strengths, career gaps, and domains proficiency.
"""
import json
import logging
from typing import Dict, Any
from src.ai.client_factory import LLMClient
from src.ai.response_validator import JSONResponseValidator
from src.prompts.resume_prompt import get_resume_analysis_prompt

logger = logging.getLogger("ai")

class ResumeAnalyzer:
    """Performs deep professional evaluations on structured resume data."""
    
    EXPECTED_SCHEMA = {
        "strong_skills": list,
        "weak_areas": list,
        "missing_skills": list,
        "resume_summary": str,
        "candidate_profile": str,
        "technical_domain": str,
        "experience_level": str
    }
    
    def __init__(self, llm_client: LLMClient, validator: JSONResponseValidator):
        self.llm_client = llm_client
        self.validator = validator

    def analyze_resume_gaps(self, parsed_resume_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluates work timeline gaps, missing core concepts, and key improvement areas.
        Validates response schema and retries once on error.
        """
        logger.info("Executing career gap analysis on structured resume...")
        
        parsed_json_str = json.dumps(parsed_resume_json, indent=2)
        system_prompt, user_prompt = get_resume_analysis_prompt(parsed_json_str)
        
        # First attempt
        try:
            logger.info("Analyzing resume - Attempt 1")
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            analyzed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if analyzed_data is not None:
                return analyzed_data
        except Exception as e:
            logger.warning(f"Attempt 1 analysis failed with error: {e}")
            
        # Retry once
        logger.info("Analysis validation failed or errored. Retrying analysis once (Attempt 2)...")
        try:
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            analyzed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if analyzed_data is not None:
                return analyzed_data
            else:
                raise ValueError("JSON validation failed on retry.")
        except Exception as e:
            logger.error(f"Resume analysis completely failed: {e}")
            raise ValueError(f"Failed to analyze resume data. System error: {e}")
