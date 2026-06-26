"""
Speech Transcriber Module
Responsibility: Interfaces with speech recognition engines to transcribe audio recording files (.wav) into text.
Employs the Strategy Pattern to swap between local Whisper model execution and a mock strategy.
"""
import logging
import os
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

HAS_WHISPER = False
try:
    import whisper
    HAS_WHISPER = True
except ImportError:
    logger.warning("openai-whisper package not installed. Local Whisper transcription will be unavailable.")


class TranscriptionStrategy(ABC):
    """Abstract interface defining required speech-to-text operations."""
    
    @abstractmethod
    def transcribe_audio(self, audio_file_path: str) -> str:
        """Transcribes the given audio file into a text string."""
        pass


class LocalWhisperStrategy(TranscriptionStrategy):
    """Executes speech-to-text locally using the openai-whisper library."""
    
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._model = None
        self._loaded = False
        logger.info(f"LocalWhisperStrategy created with model size: {model_size}")

    def load_model(self) -> None:
        """Loads the Whisper model into memory on demand."""
        if self._loaded:
            return
            
        if not HAS_WHISPER:
            raise ImportError(
                "openai-whisper library is not installed in the python environment. "
                "Please run: pip install openai-whisper"
            )
            
        logger.info(f"Loading local Whisper model ({self.model_size})...")
        try:
            self._model = whisper.load_model(self.model_size, device="cpu")
            self._loaded = True
            logger.info("Local Whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading local Whisper model: {e}")
            raise RuntimeError(f"Could not load Whisper model: {e}")

    def transcribe_audio(self, audio_file_path: str) -> str:
        """Calls Whisper model transcription pipeline on the WAV file."""
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
            
        self.load_model()
        if not self._model:
            raise RuntimeError("Whisper model is not loaded.")
            
        logger.info(f"Transcribing audio file {audio_file_path} via local Whisper...")
        try:
            # fp16=False avoids CPU warning errors
            result = self._model.transcribe(audio_file_path, fp16=False)
            text = result.get("text", "").strip()
            logger.info("Audio transcription successfully completed.")
            return text
        except Exception as e:
            logger.error(f"Error during audio transcription: {e}")
            raise RuntimeError(f"Transcription failed: {e}")


class MockTranscriberStrategy(TranscriptionStrategy):
    """Fallback transcription strategy that returns a static mock string."""
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        logger.info("Mock transcription triggered.")
        return "This is a placeholder transcript returned by the Mock Transcriber."


class SpeechTranscriber:
    """Context orchestrator executing speech-to-text via an injected strategy."""
    
    def __init__(self, strategy: TranscriptionStrategy):
        self.strategy = strategy

    def set_strategy(self, strategy: TranscriptionStrategy) -> None:
        """Swaps the active transcription backend strategy at runtime."""
        self.strategy = strategy

    def transcribe(self, audio_file_path: str) -> str:
        """Invokes the selected strategy to transcribe the audio file."""
        return self.strategy.transcribe_audio(audio_file_path)
