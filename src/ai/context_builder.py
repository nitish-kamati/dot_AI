"""
Context Builder Module
Responsibility: Aggregates resume details, role descriptions, difficulty limits, and session history
into a unified dictionary payload for LLM prompts consumption.
"""
from typing import Dict, List, Any

class ContextBuilder:
    """Assembles session factors into a clean prompt context package."""
    
    @staticmethod
    def build_session_context(
        parsed_resume: Dict[str, Any],
        job_role_title: str,
        job_role_desc: str,
        difficulty: str,
        history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Combines background documents, role descriptions, difficulty, and past questions asked.
        Returns a context dictionary.
        """
        return {
            "candidate_skills": parsed_resume.get("skills", []),
            "candidate_experience": parsed_resume.get("experience", []),
            "job_title": job_role_title,
            "job_description": job_role_desc,
            "difficulty": difficulty,
            "asked_questions": [h.get("question") for h in history if "question" in h]
        }
