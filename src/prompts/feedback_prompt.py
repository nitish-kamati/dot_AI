"""
Feedback Prompt Definitions
Responsibility: Defines prompt strings for compiling full interview session feedback summaries.
"""
from typing import Tuple

def get_feedback_prompt(
    job_title: str,
    difficulty: str,
    interview_type: str,
    averages_json: str,
    session_evaluations_json: str
) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) to synthesize all round scores into a feedback report.
    """
    system_prompt = (
        "You are an expert career coach and executive interviewer. "
        "Review the summary metrics and detailed individual question evaluations from the candidate's interview session.\n\n"
        "Generate a comprehensive qualitative synthesis of their performance including:\n"
        "1. overall_feedback: A detailed summary paragraph of how they performed relative to the expected job role and difficulty.\n"
        "2. strengths: A list of 2-5 overall thematic strengths observed across all responses.\n"
        "3. weaknesses: A list of 2-5 overall thematic areas of weakness or key knowledge gaps observed.\n"
        "4. improvement_suggestions: Actionable, prioritized feedback steps/roadmap to address these weak areas.\n\n"
        "Your response MUST be a single raw JSON object only, containing exactly the following keys:\n"
        "{\n"
        "  \"overall_feedback\": string,\n"
        "  \"strengths\": [string],\n"
        "  \"weaknesses\": [string],\n"
        "  \"improvement_suggestions\": string\n"
        "}\n\n"
        "Do NOT include any markdown block markers (such as ```json), conversational intros, or notes. Respond ONLY with valid, parsable JSON."
    )
    user_prompt = (
        f"Target Job Role: {job_title}\n"
        f"Difficulty: {difficulty}\n"
        f"Interview Type: {interview_type}\n"
        f"Session Quantitative Averages: {averages_json}\n"
        f"Detailed Answer Evaluations: {session_evaluations_json}\n"
    )
    return system_prompt, user_prompt
