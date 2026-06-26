"""
Question Generator Module
Responsibility: Synthesizes tailored mock interview questions matching candidate experience, skills, target role, and difficulty.
"""
import logging
from typing import Dict, Any, List
from src.ai.client_factory import LLMClient
from src.ai.response_validator import JSONResponseValidator
from src.prompts.question_prompt import get_question_gen_prompt

logger = logging.getLogger("ai")

class QuestionGenerator:
    """Invokes LLM prompts to synthesize highly targeted interview questions."""
    
    EXPECTED_SCHEMA = {
        "question_text": str,
        "category": str
    }
    
    def __init__(self, llm_client: LLMClient, validator: JSONResponseValidator):
        self.llm_client = llm_client
        self.validator = validator

    def generate_interview_question(
        self,
        candidate_profile_json: str,
        job_title: str,
        job_desc: str,
        difficulty: str,
        category: str,
        asked_questions: List[str]
    ) -> Dict[str, Any]:
        """
        Submits candidate background and job configuration parameters to the Gemini LLM.
        Enforces strict JSON schema validation and retry once on validation failure.
        """
        logger.info(f"Generating personalized question for role: {job_title}, category: {category}...")
        
        system_prompt, user_prompt = get_question_gen_prompt(
            candidate_profile_json=candidate_profile_json,
            job_title=job_title,
            job_desc=job_desc,
            difficulty=difficulty,
            category=category,
            asked_questions=asked_questions
        )
        
        # Attempt 1
        try:
            logger.info("Question Generation - Attempt 1")
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
        except Exception as e:
            logger.warning(f"Attempt 1 question generation failed: {e}")
            
        # Retry once
        logger.info("Question validation failed or errored. Retrying question generation once (Attempt 2)...")
        try:
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return parsed_data
            else:
                raise ValueError("JSON validation failed on retry.")
        except Exception as e:
            logger.error(f"Question generation completely failed: {e}")
            raise ValueError(f"Failed to generate question. System error: {e}")
