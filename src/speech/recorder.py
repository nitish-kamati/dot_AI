"""
Audio Recorder
Responsibility: Controls microphone recording, capturing input audio tracks and saving them to WAV files.
Uses PyAudio to read audio streams in real-time.
"""
import os
import wave
import logging
import threading
import pyaudio

logger = logging.getLogger(__name__)

class AudioRecorder:
    """Manages audio recording state and writes WAV stream buffers to disk using PyAudio."""
    
    def __init__(self):
        self.is_recording = False
        self._thread = None
        self._frames = []
        self._wave_file_path = None
        self._duration = 0
        
        # Audio configuration constants
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000
        
        self.p = None
        self.stream = None

    def start_recording(self, file_path: str) -> None:
        """Starts microphone recording on a background thread."""
        if self.is_recording:
            return
            
        logger.info(f"Starting audio recording, target file: {file_path}")
        self._wave_file_path = file_path
        self._frames = []
        self._duration = 0
        
        try:
            self.p = pyaudio.PyAudio()
            self.stream = self.p.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk
            )
            self.is_recording = True
        except Exception as e:
            logger.error(f"Failed to open microphone audio stream: {e}")
            self.is_recording = False
            if self.p:
                self.p.terminate()
            raise OSError(f"Could not open microphone: {e}. Please verify device connection.")
        
        self._thread = threading.Thread(target=self._record_loop, daemon=True)
        self._thread.start()

    def stop_recording(self) -> str:
        """Stops active microphone recording and saves the WAV file."""
        if not self.is_recording:
            return ""
            
        logger.info("Stopping audio recording.")
        self.is_recording = False
        if self._thread:
            self._thread.join()
        
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.p:
                self.p.terminate()
        except Exception as e:
            logger.error(f"Error during audio stream cleanup: {e}")
            
        self._save_wav()
        return self._wave_file_path or ""

    def cancel_recording(self) -> None:
        """Stops recording and deletes any temporary file frames without saving."""
        logger.info("Canceling audio recording.")
        self.is_recording = False
        if self._thread:
            self._thread.join()
            
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.p:
                self.p.terminate()
        except Exception as e:
            logger.error(f"Error during audio stream cancel cleanup: {e}")
            
        self._frames = []
        self._wave_file_path = None
        self._duration = 0

    def _record_loop(self) -> None:
        """Private loop to capture audio buffers."""
        import time
        start_time = time.time()
        
        while self.is_recording:
            try:
                # read chunk
                data = self.stream.read(self.chunk)
                self._frames.append(data)
                self._duration = int(time.time() - start_time)
            except Exception as e:
                logger.error(f"Error reading audio frames from microphone: {e}")
                break

    def _save_wav(self) -> None:
        """Saves the recorded audio frames into a standard mono WAV file."""
        if not self._wave_file_path or not self._frames:
            return
            
        os.makedirs(os.path.dirname(os.path.abspath(self._wave_file_path)), exist_ok=True)
        try:
            # Create a wave file and write frames
            p_temp = pyaudio.PyAudio()
            sample_size = p_temp.get_sample_size(self.format)
            p_temp.terminate()
            
            with wave.open(self._wave_file_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(sample_size)
                wf.setframerate(self.rate)
                wf.writeframes(b''.join(self._frames))
            logger.info("Saved WAV audio file successfully.")
        except Exception as e:
            logger.error(f"Error saving audio file WAV: {e}")

    def get_duration(self) -> int:
        """Returns the recorded duration in seconds."""
        return self._duration
