"""
Logging Configuration
Responsibility: Setup simple file and stream logging for the application.
Provides distinct loggers for:
  - general application logs (app.log)
  - error logs (error.log)
  - AI engine specific interaction logs (ai.log)
"""
import os
import logging

def setup_logging(log_dir="storage/logs"):
    """Creates directory for logs and configures handlers."""
    os.makedirs(log_dir, exist_ok=True)
    
    # Base formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Root Logger for general application logging
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    root_logger.handlers = []
    
    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    
    # App File Handler
    app_handler = logging.FileHandler(
        os.path.join(log_dir, "app.log"), encoding="utf-8"
    )
    app_handler.setFormatter(formatter)
    app_handler.setLevel(logging.INFO)
    root_logger.addHandler(app_handler)
    
    # Error File Handler (Only logs WARNING and above to error.log)
    error_handler = logging.FileHandler(
        os.path.join(log_dir, "error.log"), encoding="utf-8"
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.WARNING)
    root_logger.addHandler(error_handler)
    
    # AI Logger (Specific logger for AI operations in ai.log)
    ai_logger = logging.getLogger("ai")
    ai_logger.setLevel(logging.INFO)
    ai_logger.propagate = False  # Avoid duplicates in root logger
    
    ai_file_handler = logging.FileHandler(
        os.path.join(log_dir, "ai.log"), encoding="utf-8"
    )
    ai_file_handler.setFormatter(formatter)
    ai_logger.addHandler(ai_file_handler)
    
    # Add console to AI logger as well for debugging
    ai_logger.addHandler(console_handler)

    logging.info("Logging successfully initialized.")
