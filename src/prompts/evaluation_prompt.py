"""
Evaluation Prompt Definitions
Responsibility: Defines prompt strings for grading candidate responses.
"""
from typing import Tuple

def get_evaluation_prompt(
    question_text: str,
    answer_text: str,
    candidate_resume_context: str,
    job_title: str,
    job_desc: str,
    difficulty: str,
    interview_type: str
) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) to score a candidate's answer.
    """
    system_prompt = (
        "You are an expert technical interviewer and performance grader. "
        "Evaluate the candidate's answer for the given question, taking into account their resume context, "
        "the target job role, expected difficulty level, and interview type.\n\n"
        "Score the response on a scale of 0.0 to 10.0 for each of the following rubrics:\n"
        "1. technical_score: Accuracy and depth of technical knowledge.\n"
        "2. communication_score: Clarity, articulation, and professional tone.\n"
        "3. completeness_score: Thoroughness in addressing all aspects of the question.\n"
        "4. relevance_score: Focus on the question topic without unnecessary rambling.\n"
        "5. confidence_score: Assuredness and conviction in delivery.\n"
        "6. overall_score: Weighted composite rating representing the quality of the answer.\n\n"
        "In addition, extract qualitative feedback fields:\n"
        "- strengths: List of strong points or correct assertions made in the answer.\n"
        "- weaknesses: List of incorrect, incomplete, or weak assertions in the answer.\n"
        "- missing_concepts: List of essential terminologies, technologies, or concepts the candidate failed to mention.\n"
        "- improvement_suggestions: Actionable instructions on how the candidate can refine this specific answer.\n"
        "- ideal_answer: A model, high-scoring response for this question matching the candidate's level.\n"
        "- examples_used: List of concrete projects, tools, or scenarios referenced by the candidate as evidence.\n\n"
        "Your response MUST be a single raw JSON object only, containing exactly the following keys:\n"
        "{\n"
        "  \"technical_score\": float,\n"
        "  \"communication_score\": float,\n"
        "  \"completeness_score\": float,\n"
        "  \"relevance_score\": float,\n"
        "  \"confidence_score\": float,\n"
        "  \"overall_score\": float,\n"
        "  \"strengths\": [string],\n"
        "  \"weaknesses\": [string],\n"
        "  \"missing_concepts\": [string],\n"
        "  \"improvement_suggestions\": string,\n"
        "  \"ideal_answer\": string,\n"
        "  \"examples_used\": [string]\n"
        "}\n\n"
        "Do NOT output any markdown tags (such as ```json), preambles, or explanations. Respond ONLY with valid, parsable JSON."
    )
    
    user_prompt = (
        f"Question Asked: {question_text}\n"
        f"Candidate's Answer: {answer_text}\n"
        f"Candidate Resume Context: {candidate_resume_context}\n"
        f"Target Job Role: {job_title}\n"
        f"Job Description: {job_desc}\n"
        f"Difficulty: {difficulty}\n"
        f"Interview Type: {interview_type}\n"
    )
    return system_prompt, user_prompt
