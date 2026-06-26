"""
Resume Prompt Definitions
Responsibility: Defines system and user instruction prompts for resume parsing, analyzing, and summarizing.
Specifies exact structural JSON schemas to ensure reliable output validation.
"""
from typing import Tuple

def get_resume_parse_prompt(raw_text: str) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) to parse raw resume text into a structured JSON schema.
    """
    system_prompt = (
        "You are an elite automated resume parsing API. Your task is to extract structural details from "
        "the raw resume text and output a valid JSON object. Do not include any markdown format blocks, "
        "conversational preamble, or explanations. Return strictly valid JSON matching the schema below.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        '  "full_name": "string or null",\n'
        '  "email": "string or null",\n'
        '  "phone": "string or null",\n'
        '  "skills": ["string"],\n'
        '  "programming_languages": ["string"],\n'
        '  "frameworks": ["string"],\n'
        '  "tools": ["string"],\n'
        '  "education": [\n'
        "    {\n"
        '      "institution": "string",\n'
        '      "degree": "string",\n'
        '      "start_year": "string or null",\n'
        '      "end_year": "string or null"\n'
        "    }\n"
        "  ],\n"
        '  "experience": [\n'
        "    {\n"
        '      "company": "string",\n'
        '      "role": "string",\n'
        '      "description": "string",\n'
        '      "start_date": "string or null",\n'
        '      "end_date": "string or null"\n'
        "    }\n"
        "  ],\n"
        '  "projects": ["string"],\n'
        '  "certifications": ["string"],\n'
        '  "achievements": ["string"]\n'
        "}"
    )
    user_prompt = f"Parse the following raw resume text and output strictly valid JSON conforming to the schema:\n\n{raw_text}"
    return system_prompt, user_prompt

def get_resume_analysis_prompt(parsed_json_str: str) -> Tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) to analyze professional skill gaps, strengths, and experience level.
    """
    system_prompt = (
        "You are an expert AI Career Counselor and Technical Recruiter. Analyze the parsed resume JSON data "
        "and generate a career diagnostic summary. Output strictly valid JSON matching the schema below. "
        "Do not include conversational preamble, explanations, or markdown format blocks.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        '  "strong_skills": ["string"],\n'
        '  "weak_areas": ["string"],\n'
        '  "missing_skills": ["string"],\n'
        '  "resume_summary": "string describing professional background briefly",\n'
        '  "candidate_profile": "string providing detailed candidate context",\n'
        '  "technical_domain": "string (e.g. Backend Development, Machine Learning Engineering)",\n'
        '  "experience_level": "string (e.g. Junior, Mid-Level, Senior)"\n'
        "}"
    )
    user_prompt = f"Analyze the following parsed resume JSON data and output strictly valid JSON conforming to the schema:\n\n{parsed_json_str}"
    return system_prompt, user_prompt
