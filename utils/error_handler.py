"""
JARVIS GOAT — Error Handling
Custom exceptions, decorators, and user-friendly error messages.
"""

import asyncio
import functools
import traceback
from typing import Callable

from utils.logger import logger


# ── Custom Exceptions ──────────────────────────────────────────
class JarvisError(Exception):
    """Base exception for all JARVIS errors."""
    pass


class OllamaError(JarvisError):
    """Ollama LLM related errors."""
    pass


class VoiceError(JarvisError):
    """Voice input/output errors."""
    pass


class TTSError(VoiceError):
    """Text-to-Speech errors."""
    pass


class STTError(VoiceError):
    """Speech-to-Text errors."""
    pass


class ToolExecutionError(JarvisError):
    """Error executing a tool/action."""
    pass


class MemoryError(JarvisError):
    """Database / memory errors."""
    pass


class SecurityError(JarvisError):
    """Security-related errors."""
    pass


class ConfigurationError(JarvisError):
    """Configuration errors."""
    pass


# ── User-Friendly Messages (Hinglish) ─────────────────────────
_FRIENDLY_MESSAGES = {
    OllamaError: "Boss, Ollama se baat nahi ho pa rahi. Check karo ki Ollama chal raha hai.",
    VoiceError: "Voice system mein kuch problem hai, Boss.",
    TTSError: "Bol nahi pa raha hoon abhi, Boss. Speaker check karo.",
    STTError: "Sun nahi paaya, Boss. Dobara boliye?",
    ToolExecutionError: "Yeh kaam karte waqt kuch gadbad ho gayi, Boss.",
    MemoryError: "Memory mein kuch problem aa gayi, Boss.",
    SecurityError: "Security check fail ho gaya, Boss.",
    ConfigurationError: "Configuration mein kuch galat hai, Boss.",
    JarvisError: "Kuch unexpected ho gaya, Boss. Lekin main handle kar raha hoon.",
}


def get_friendly_message(error: Exception) -> str:
    """Get a user-friendly Hinglish message for an error."""
    for err_type, message in _FRIENDLY_MESSAGES.items():
        if isinstance(error, err_type):
            return message
    return "Boss, ek chhoti si problem aayi hai. Main fix karne ki koshish kar raha hoon."


# ── Error Handler Decorator ───────────────────────────────────
def handle_errors(
    user_message: str = None,
    reraise: bool = False,
    default_return=None,
):
    """
    Decorator for graceful error handling.

    Usage:
        @handle_errors(user_message="Kuch problem ho gayi")
        async def risky_function():
            ...
    """

    def decorator(func: Callable):
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except JarvisError as e:
                msg = user_message or get_friendly_message(e)
                logger.error(f"{func.__name__}: {e} — {msg}")
                if reraise:
                    raise
                return default_return
            except Exception as e:
                msg = user_message or get_friendly_message(e)
                logger.error(
                    f"{func.__name__}: Unexpected error: {e}\n"
                    f"{traceback.format_exc()}"
                )
                if reraise:
                    raise
                return default_return

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except JarvisError as e:
                msg = user_message or get_friendly_message(e)
                logger.error(f"{func.__name__}: {e} — {msg}")
                if reraise:
                    raise
                return default_return
            except Exception as e:
                msg = user_message or get_friendly_message(e)
                logger.error(
                    f"{func.__name__}: Unexpected error: {e}\n"
                    f"{traceback.format_exc()}"
                )
                if reraise:
                    raise
                return default_return

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def install_global_handler():
    """Install a global exception handler for uncaught exceptions."""
    import sys

    def _handler(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        logger.critical(
            f"Uncaught exception: {exc_value}\n"
            f"{''.join(traceback.format_tb(exc_tb))}"
        )

    sys.excepthook = _handler
