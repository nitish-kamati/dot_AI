"""
JSON Response Validator
Responsibility: Parses and validates LLM responses to ensure structural integrity and correct schemas.
Triggers warnings and formats fallbacks if fields are missing or improperly typed.
"""
import json
import re
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("ai")

class JSONResponseValidator:
    """Isolates, parses, and validates JSON payloads from raw LLM output text strings."""
    
    @staticmethod
    def extract_json_block(text: str) -> str:
        """Helper to extract JSON substrings from common markdown blocks or conversational text preambles."""
        # Clean text
        text = text.strip()
        
        # Search for ```json ... ``` blocks
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Fallback to search for first { and last }
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start:end+1].strip()
            
        return text

    def validate_schema(self, raw_response: str, expected_schema: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Parses LLM output string, extracts JSON, and verifies key existence and types.
        Returns the validated dictionary, or None if validation fails.
        """
        try:
            json_str = self.extract_json_block(raw_response)
            parsed_data = json.loads(json_str)
            
            if not isinstance(parsed_data, dict):
                logger.error("Parsed data is not a JSON object (dictionary)")
                return None
                
            # Perform schema key checks
            for field, expected_type in expected_schema.items():
                if field not in parsed_data:
                    logger.warning(f"Validation failed: missing field '{field}'")
                    return None
                
                # Check list/dict types
                val = parsed_data[field]
                if val is not None:
                    if expected_type == list and not isinstance(val, list):
                        logger.warning(f"Validation failed: field '{field}' is not a list")
                        return None
                    elif expected_type == dict and not isinstance(val, dict):
                        logger.warning(f"Validation failed: field '{field}' is not a dictionary")
                        return None
                    elif expected_type == str and not isinstance(val, str):
                        # Convert to string if it's some other scalar
                        parsed_data[field] = str(val)
            
            logger.info("JSON response successfully parsed and validated.")
            return parsed_data
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Error parsing or validating JSON from LLM: {e}. Raw input: {raw_response[:200]}...")
            return None
