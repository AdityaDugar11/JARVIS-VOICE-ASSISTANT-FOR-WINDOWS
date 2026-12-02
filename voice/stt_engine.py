"""
JARVIS GOAT — Speech-to-Text Engine
Uses Google Speech Recognition (free), with continuous listening support.
"""

import asyncio
import queue
import threading
from typing import Optional, Callable

from utils.logger import logger
from utils.error_handler import STTError

try:
    import speech_recognition as sr
    _SR_AVAILABLE = True
except ImportError:
    _SR_AVAILABLE = False
    logger.warning("SpeechRecognition not installed. Run: pip install SpeechRecognition pyaudio")


class STTEngine:
    """Google Speech Recognition based speech-to-text engine."""

    def __init__(
        self,
        language: str = "en-US",
        timeout: int = 8,
        phrase_limit: int = 20,
    ):
        self.language = language
        self.timeout = timeout
        self.phrase_limit = phrase_limit
        self._listening = False
        self._recognizer = sr.Recognizer() if _SR_AVAILABLE else None
        self._mic = None
        self._stop_event = threading.Event()
        self._result_queue: queue.Queue = queue.Queue()

        if self._recognizer:
            # Tune recognizer — higher pause = waits longer before deciding user is done
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.energy_threshold = 300
            self._recognizer.pause_threshold = 2.0   # Wait 2s of silence before stopping
            self._recognizer.non_speaking_duration = 1.0  # Min silence to consider a pause
            self._recognizer.phrase_threshold = 0.3   # Min speech to consider a phrase
            logger.info(f"STT Engine initialized — language={language}")
        else:
            logger.error("STT Engine could not initialize — missing dependencies")

    async def listen_once(self, language: str = None) -> Optional[str]:
        """
        Listen for a single phrase and return recognized text.

        Returns None if nothing was recognized or on error.
        """
        if not _SR_AVAILABLE:
            logger.error("SpeechRecognition not available")
            return None

        lang = language or self.language
        logger.debug(f"Listening for speech (lang={lang})...")

        try:
            # Run blocking listen in thread pool
            text = await asyncio.get_event_loop().run_in_executor(
                None, self._listen_blocking, lang
            )
            if text:
                logger.info(f"STT recognized: {text}")
            return text
        except Exception as e:
            logger.error(f"STT listen error: {e}")
            return None

    def _listen_blocking(self, language: str) -> Optional[str]:
        """Blocking listen call (runs in executor)."""
        try:
            with sr.Microphone() as source:
                logger.debug("Adjusting for ambient noise...")
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                logger.debug("Listening...")

                audio = self._recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_limit,
                )

            # Try Google Speech Recognition (free)
            text = self._recognizer.recognize_google(audio, language=language)
            return text.strip()

        except sr.WaitTimeoutError:
            logger.debug("No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Google Speech API error: {e}")
            return None
        except OSError as e:
            logger.error(f"Microphone error: {e}")
            return None

    async def listen_continuous(
        self,
        callback: Callable[[str], None],
        language: str = None,
    ):
        """
        Continuously listen and call callback with recognized text.

        Args:
            callback: Called with each recognized phrase
            language: Override language
        """
        if not _SR_AVAILABLE:
            logger.error("SpeechRecognition not available")
            return

        lang = language or self.language
        self._listening = True
        self._stop_event.clear()
        logger.info("Starting continuous listening...")

        while not self._stop_event.is_set():
            text = await self.listen_once(lang)
            if text:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(text)
                    else:
                        callback(text)
                except Exception as e:
                    logger.error(f"Callback error: {e}")

        self._listening = False
        logger.info("Continuous listening stopped")

    def stop_listening(self):
        """Stop continuous listening."""
        self._stop_event.set()
        self._listening = False
        logger.debug("STT stop signal sent")

    @property
    def is_listening(self) -> bool:
        return self._listening

    def check_microphone(self) -> bool:
        """Check if microphone is available."""
        if not _SR_AVAILABLE:
            return False
        try:
            mics = sr.Microphone.list_microphone_names()
            logger.info(f"Found {len(mics)} microphone(s): {mics[:3]}")
            return len(mics) > 0
        except Exception as e:
            logger.error(f"Microphone check failed: {e}")
            return False
