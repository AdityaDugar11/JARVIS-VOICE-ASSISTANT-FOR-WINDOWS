"""
JARVIS GOAT — Safety Confirmation System
Requires voice/text confirmation before executing destructive actions.
"""

import asyncio
from typing import Optional

from utils.logger import logger, action_logger


# Actions that ALWAYS require confirmation
DESTRUCTIVE_KEYWORDS = {
    "shutdown", "restart", "delete", "format", "remove",
    "uninstall", "wipe", "erase",
}

# Confirmation words → True / False
CONFIRM_YES = {"yes", "yeah", "yep", "haan", "ha", "confirm", "sure", "ok", "okay", "do it", "proceed"}
CONFIRM_NO = {"no", "nah", "nahi", "cancel", "stop", "don't", "abort", "mat karo", "ruk"}


def needs_confirmation(action: str, params: dict = None) -> bool:
    """
    Check if an action requires user confirmation.

    Returns True for destructive actions like delete, shutdown, etc.
    """
    # Check action type
    if action.lower() in ("system",):
        command = (params or {}).get("command", "").lower()
        if command in ("shutdown", "restart", "format"):
            return True

    if action.lower() in ("file",):
        operation = (params or {}).get("operation", "").lower()
        if operation in ("delete", "remove", "wipe"):
            return True

    # Generic keyword check
    action_lower = action.lower()
    return any(kw in action_lower for kw in DESTRUCTIVE_KEYWORDS)


def parse_confirmation(response: str) -> Optional[bool]:
    """
    Parse a user response as confirmation or denial.

    Returns:
        True if confirmed, False if denied, None if unclear.
    """
    if not response:
        return None

    response_lower = response.strip().lower()

    # Check for yes
    for word in CONFIRM_YES:
        if word in response_lower:
            return True

    # Check for no
    for word in CONFIRM_NO:
        if word in response_lower:
            return False

    return None


async def request_voice_confirmation(
    stt_engine,
    tts_engine,
    action_description: str,
    timeout: int = 10,
) -> bool:
    """
    Ask user for voice confirmation before a destructive action.

    Args:
        stt_engine: Speech-to-text engine for listening
        tts_engine: Text-to-speech engine for asking
        action_description: Human-readable description of the action
        timeout: Seconds to wait for response

    Returns:
        True if user confirms, False otherwise.
    """
    # Ask for confirmation
    prompt = f"Boss, kya aap sure hain? Main {action_description} karne waala hoon. Haan ya na bolo."
    logger.info(f"🔒 Requesting confirmation: {action_description}")
    action_logger.info(f"CONFIRMATION_REQUESTED: {action_description}")

    await tts_engine.speak(prompt)

    # Listen for response
    try:
        response = await asyncio.wait_for(
            stt_engine.listen_once(),
            timeout=timeout,
        )
    except asyncio.TimeoutError:
        logger.info("⏰ Confirmation timed out — action cancelled")
        await tts_engine.speak("Time out ho gaya, Boss. Action cancel kar diya.")
        action_logger.info(f"CONFIRMATION_TIMEOUT: {action_description}")
        return False

    if response is None:
        await tts_engine.speak("Samajh nahi aaya, Boss. Action cancel kar diya for safety.")
        action_logger.info(f"CONFIRMATION_UNCLEAR: {action_description}")
        return False

    result = parse_confirmation(response)

    if result is True:
        logger.info(f"✅ User confirmed: {action_description}")
        action_logger.info(f"CONFIRMED: {action_description}")
        return True
    elif result is False:
        logger.info(f"❌ User denied: {action_description}")
        await tts_engine.speak("Theek hai Boss, cancel kar diya.")
        action_logger.info(f"DENIED: {action_description}")
        return False
    else:
        await tts_engine.speak("Samajh nahi aaya, Boss. Safety ke liye cancel kar diya.")
        action_logger.info(f"CONFIRMATION_UNCLEAR: {action_description}")
        return False


async def request_text_confirmation(action_description: str) -> bool:
    """
    Ask for text-based confirmation (fallback when no mic).

    Returns True if confirmed.
    """
    print(f"\n⚠️  CONFIRMATION REQUIRED: {action_description}")
    print("   Type 'yes' to confirm, 'no' to cancel: ", end="", flush=True)

    try:
        response = await asyncio.get_event_loop().run_in_executor(
            None, input
        )
        result = parse_confirmation(response)
        if result is True:
            action_logger.info(f"CONFIRMED (text): {action_description}")
            return True
        action_logger.info(f"DENIED (text): {action_description}")
        return False
    except (EOFError, KeyboardInterrupt):
        action_logger.info(f"CANCELLED (interrupt): {action_description}")
        return False
