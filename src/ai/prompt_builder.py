"""
Prompt Builder Module
Responsibility: Assembles and renders system and user instruction prompts.
Bridges prompt definitions (in the prompts package) and the AI Engine drivers.
"""
from typing import Callable, Tuple, Any

class PromptBuilder:
    """Invokes prompt generating functions with variable arguments."""
    
    @staticmethod
    def render_prompt(prompt_func: Callable[..., Tuple[str, str]], **kwargs: Any) -> Tuple[str, str]:
        """
        Executes the given prompt function passing context parameters.
        Returns a tuple of (system_prompt, user_prompt).
        """
        # Call prompt function with injected arguments
        return prompt_func(**kwargs)
