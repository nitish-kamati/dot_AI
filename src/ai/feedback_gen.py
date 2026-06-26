"""
Feedback Generator Module
Responsibility: Combines evaluations from all interview questions into a cohesive feedback summary report.
Maps conceptual gap lists and sets up improvement blueprints.
"""
import json
import logging
from typing import List, Dict, Any
from src.ai.client_factory import LLMClient
from src.ai.response_validator import JSONResponseValidator
from src.prompts.feedback_prompt import get_feedback_prompt

logger = logging.getLogger("ai")

class FeedbackGenerator:
    """Summarizes user outcomes across all mock rounds."""
    
    EXPECTED_SCHEMA = {
        "overall_feedback": str,
        "strengths": list,
        "weaknesses": list,
        "improvement_suggestions": str
    }
    
    def __init__(self, llm_client: LLMClient, validator: JSONResponseValidator):
        self.llm_client = llm_client
        self.validator = validator

    def compile_session_report(
        self,
        job_title: str,
        difficulty: str,
        interview_type: str,
        averages: Dict[str, float],
        evaluations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Compiles strengths, weaknesses, and overall coaching suggestions across all question evaluations.
        Enforces schema validations and retries once on failure.
        """
        logger.info("Compiling overall session feedback summary report...")
        
        averages_json = json.dumps(averages, indent=2)
        evaluations_json = json.dumps(evaluations, indent=2)
        
        system_prompt, user_prompt = get_feedback_prompt(
            job_title=job_title,
            difficulty=difficulty,
            interview_type=interview_type,
            averages_json=averages_json,
            session_evaluations_json=evaluations_json
        )
        
        # Attempt 1
        try:
            logger.info("Session Feedback compilation - Attempt 1")
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
        except Exception as e:
            logger.warning(f"Attempt 1 session feedback compilation failed: {e}")
            
        # Retry once
        logger.info("Session feedback validation failed. Retrying feedback synthesis once (Attempt 2)...")
        try:
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
            else:
                raise ValueError("JSON validation failed on retry.")
        except Exception as e:
            logger.error(f"Session feedback compilation completely failed: {e}")
            raise ValueError(f"Failed to synthesize interview feedback report. System error: {e}")
