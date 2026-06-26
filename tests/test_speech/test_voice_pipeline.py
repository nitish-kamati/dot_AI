"""
Voice Pipeline Tests
Responsibility: Verifies transcription strategy behaviors and mocks.
"""
import pytest
from unittest.mock import MagicMock
import os
import sys

from src.speech.transcriber import SpeechTranscriber, MockTranscriberStrategy, LocalWhisperStrategy

def test_mock_transcriber_strategy():
    strategy = MockTranscriberStrategy()
    transcriber = SpeechTranscriber(strategy)
    text = transcriber.transcribe("fake_audio.wav")
    assert text == "This is a placeholder transcript returned by the Mock Transcriber."

def test_local_whisper_strategy_mocked(monkeypatch):
    # Mock whisper module
    mock_whisper = MagicMock()
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"text": "Hello world from mocked Whisper"}
    mock_whisper.load_model.return_value = mock_model
    
    # Patch whisper directly in the transcriber module to avoid import cache issues
    monkeypatch.setattr("src.speech.transcriber.whisper", mock_whisper)
    monkeypatch.setattr("src.speech.transcriber.HAS_WHISPER", True)
    
    # Instantiate strategy
    strategy = LocalWhisperStrategy(model_size="tiny")
    transcriber = SpeechTranscriber(strategy)
    
    # Mock os.path.exists to return True only for target test file
    orig_exists = os.path.exists
    monkeypatch.setattr(os.path, "exists", lambda path: True if path == "test_recording.wav" else orig_exists(path))
    
    # Run transcription
    text = transcriber.transcribe("test_recording.wav")
    
    assert text == "Hello world from mocked Whisper"
    mock_whisper.load_model.assert_called_once_with("tiny", device="cpu")
    mock_model.transcribe.assert_called_once_with("test_recording.wav", fp16=False)
