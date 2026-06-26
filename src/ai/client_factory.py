"""
AI Client Factory
Responsibility: Initializes and exposes wrapper objects for LLM interaction.
Exposes a unified interface for the Google Gemini API.
"""
import os
import logging
from abc import ABC, abstractmethod
from typing import Optional
import google.generativeai as genai

logger = logging.getLogger("ai")

class LLMClient(ABC):
    """Abstract interface defining required LLM wrapper operations."""
    
    @abstractmethod
    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        """Call LLM context and fetch output strings."""
        pass


class GeminiClient(LLMClient):
    """Google Gemini API wrapper client implementation."""
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.5-flash"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name
        self._initialized = False
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(model_name)
            self._initialized = True
            logger.info(f"GeminiClient successfully initialized with model: {model_name}")
        else:
            logger.warning("Gemini API Key missing. Operations using GeminiClient will fail.")

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        """Invokes the Gemini Model with a custom system and user instruction payload."""
        if not self._initialized:
            raise ValueError("Gemini API key is not configured.")
        
        logger.info(f"Calling Gemini API model: {self.model_name}...")
        try:
            # Combine or pass as arguments. In python-generativeai, system instructions can be specified in model setup
            # or in the generation request config. For simple calls, we combine or use system_instruction.
            # Using model configuration:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=system_prompt
            )
            response = model.generate_content(user_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error in Gemini Client during API call: {e}")
            raise e


class AIClientFactory:
    """Factory builder initializing specific LLM implementations."""
    
    @staticmethod
    def get_client(model_name: str = "gemini-2.5-flash") -> LLMClient:
        """Factory method returning an initialized LLMClient instance."""
        api_key = os.getenv("GEMINI_API_KEY")
        # In version 1, only Gemini is supported. No local Ollama implementation.
        return GeminiClient(api_key=api_key, model_name=model_name)
