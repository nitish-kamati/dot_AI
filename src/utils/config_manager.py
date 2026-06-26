"""
Configuration Manager
Responsibility: Singleton class loading setting profiles from YAML files and env maps.
Provides thread-safe access to application-wide constants.
"""
import os
import yaml
import logging
from typing import Any, Optional
from threading import Lock
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class ConfigManager:
    """Singleton tracking system configuration profiles and env flags."""
    _instance = None
    _lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if not cls._instance:
                cls._instance = super(ConfigManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, config_path: str = "config/settings.yaml"):
        if self._initialized:
            return
            
        logger.info(f"Loading application settings from path: {config_path}")
        
        # Load environment flags (.env)
        load_dotenv()
        
        self.config_path = config_path
        self.settings = {}
        
        # Parse YAML configuration
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    self.settings = yaml.safe_load(f) or {}
            except Exception as e:
                logger.error(f"Failed to parse settings YAML file: {e}")
        else:
            logger.warning(f"Settings file missing at {config_path}. Using fallback defaults.")
            
        self._initialized = True

    def get(self, key_path: str, default: Any = None) -> Any:
        """Retrieves a configuration value using a dot-notation key (e.g. 'ui.theme')."""
        keys = key_path.split(".")
        val = self.settings
        try:
            for k in keys:
                val = val[k]
            return val
        except (KeyError, TypeError):
            return default

    @property
    def gemini_api_key(self) -> Optional[str]:
        """Exposes loaded GEMINI_API_KEY from environment."""
        return os.getenv("GEMINI_API_KEY")
