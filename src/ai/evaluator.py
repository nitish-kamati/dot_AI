"""
Answer Evaluator Module
Responsibility: Grades candidate responses against standard rubrics and outputs feedback reports.
"""
import logging
from typing import Dict, Any
from src.ai.client_factory import LLMClient
from src.ai.response_validator import JSONResponseValidator
from src.prompts.evaluation_prompt import get_evaluation_prompt

logger = logging.getLogger("ai")

class AnswerEvaluator:
    """Invokes LLM prompts to grade candidate responses and retrieve qualitative feedback."""
    
    EXPECTED_SCHEMA = {
        "technical_score": float,
        "communication_score": float,
        "completeness_score": float,
        "relevance_score": float,
        "confidence_score": float,
        "overall_score": float,
        "strengths": list,
        "weaknesses": list,
        "missing_concepts": list,
        "improvement_suggestions": str,
        "ideal_answer": str,
        "examples_used": list
    }
    
    def __init__(self, llm_client: LLMClient, validator: JSONResponseValidator):
        self.llm_client = llm_client
        self.validator = validator

    def evaluate_response(
        self,
        question_text: str,
        answer_text: str,
        candidate_resume_context: str,
        job_title: str,
        job_desc: str,
        difficulty: str,
        interview_type: str
    ) -> Dict[str, Any]:
        """
        Sends the question, answer, and metadata context to the Gemini LLM.
        Validates the output against the expected rubrics schema, retrying once on failure.
        """
        logger.info(f"Evaluating candidate response for job role: {job_title}...")
        
        system_prompt, user_prompt = get_evaluation_prompt(
            question_text=question_text,
            answer_text=answer_text,
            candidate_resume_context=candidate_resume_context,
            job_title=job_title,
            job_desc=job_desc,
            difficulty=difficulty,
            interview_type=interview_type
        )
        
        # Attempt 1
        try:
            logger.info("Answer Evaluation - Attempt 1")
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            # JSONResponseValidator validate_schema can handle conversion of numeric types if specified
            # but to be safe, we validate and coerce if needed.
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return self._coerce_scores(parsed_data)
        except Exception as e:
            logger.warning(f"Attempt 1 answer evaluation failed: {e}")
            
        # Retry once
        logger.info("Evaluation validation failed or errored. Retrying evaluation once (Attempt 2)...")
        try:
            raw_response = self.llm_client.generate_text(system_prompt, user_prompt)
            parsed_data = self.validator.validate_schema(raw_response, self.EXPECTED_SCHEMA)
            if parsed_data is not None:
                return self._coerce_scores(parsed_data)
            else:
                raise ValueError("JSON validation failed on retry.")
        except Exception as e:
            logger.error(f"Answer evaluation completely failed: {e}")
            raise ValueError(f"Failed to evaluate answer. System error: {e}")

    def _coerce_scores(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Ensures that score keys are float values."""
        score_keys = [
            "technical_score",
            "communication_score",
            "completeness_score",
            "relevance_score",
            "confidence_score",
            "overall_score"
        ]
        for key in score_keys:
            if key in data:
                try:
                    data[key] = float(data[key])
                except (TypeError, ValueError):
                    data[key] = 0.0
        return data
