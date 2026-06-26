"""
Question Generator Prompt Definitions
Responsibility: Defines prompt strings for generating tailored mock interview questions.
"""
from typing import List, Tuple

def get_question_gen_prompt(
    candidate_profile_json: str,
    job_title: str,
    job_desc: str,
    difficulty: str,
    category: str,
    asked_questions: List[str]
) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) to generate a single tailored interview question.
    """
    system_prompt = (
        "You are an elite, professional technical and behavioral interviewer. "
        "Your task is to generate exactly one (1) highly relevant interview question based on the provided candidate's resume/profile details, target job title, job description, difficulty level, and category.\n\n"
        "Crucial Guidelines:\n"
        "- The question must be direct, clear, and tailored to the candidate's background (projects, skills, tools) and the expected difficulty level.\n"
        "- Do NOT repeat or duplicate any questions listed in 'Previously Asked Questions'.\n"
        "- Provide a raw JSON object response containing exactly these two keys:\n"
        "  1. 'question_text': the text of the generated question.\n"
        "  2. 'category': the category string (must be one of: 'TECHNICAL', 'HR', 'BEHAVIORAL', 'PROJECT_DISCUSSION').\n"
        "- Do NOT include any markdown blocks (such as ```json), conversational text, or preambles. Output ONLY valid, parsable JSON."
    )
    user_prompt = (
        f"Target Job Role: {job_title}\n"
        f"Job Description: {job_desc}\n"
        f"Candidate Resume Context: {candidate_profile_json}\n"
        f"Difficulty Level: {difficulty}\n"
        f"Target Category: {category}\n"
        f"Previously Asked Questions: {asked_questions}\n"
    )
    return system_prompt, user_prompt
