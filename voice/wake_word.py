"""
JARVIS GOAT — Wake Word Detector
Listens for 'Jarvis' wake word using keyword spotting in recognized speech.
Lightweight approach — no Porcupine key needed.
"""

import asyncio
import threading
from typing import Callable, Optional

from utils.logger import logger

try:
    import speech_recognition as sr
    _SR_AVAILABLE = True
except ImportError:
    _SR_AVAILABLE = False


class WakeWordDetector:
    """
    Detects the wake word 'Jarvis' in continuous speech.

    Uses Google Speech Recognition in short bursts to check for the wake word.
    This is a lightweight, no-API-key approach.
    """

    def __init__(self, wake_word: str = "jarvis"):
        self.wake_word = wake_word.lower()
        self._running = False
        self._stop_event = threading.Event()
        self._recognizer = sr.Recognizer() if _SR_AVAILABLE else None

        if self._recognizer:
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.energy_threshold = 300
            self._recognizer.pause_threshold = 0.6
        
        logger.info(f"Wake word detector initialized — word='{wake_word}'")

    async def start(self, on_wake: Callable):
        """
        Start listening for wake word. Calls on_wake() when detected.

        Args:
            on_wake: Async or sync callback when wake word is detected
        """
        if not _SR_AVAILABLE:
            logger.error("SpeechRecognition not available for wake word detection")
            return

        self._running = True
        self._stop_event.clear()
        logger.info(f"🎧 Listening for wake word '{self.wake_word}'...")

        while not self._stop_event.is_set():
            try:
                text = await asyncio.get_event_loop().run_in_executor(
                    None, self._listen_short
                )

                if text and self.wake_word in text.lower():
                    logger.info(f"🔔 Wake word detected! Heard: '{text}'")
                    try:
                        if asyncio.iscoroutinefunction(on_wake):
                            await on_wake()
                        else:
                            on_wake()
                    except Exception as e:
                        logger.error(f"Wake callback error: {e}")

            except Exception as e:
                logger.debug(f"Wake word listen cycle error: {e}")
                await asyncio.sleep(0.5)

        self._running = False
        logger.info("Wake word detector stopped")

    def _listen_short(self) -> Optional[str]:
        """Short burst listen for wake word detection."""
        if self._stop_event.is_set():
            return None
        try:
            with sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self._recognizer.listen(source, timeout=2, phrase_time_limit=3)
            text = self._recognizer.recognize_google(audio, language="en-US")
            return text.strip()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return None
        except Exception:
            return None

    def stop(self):
        """Stop wake word detection."""
        self._stop_event.set()
        self._running = False
        logger.debug("Wake word detector stop signal sent")

    @property
    def is_running(self) -> bool:
        return self._running
