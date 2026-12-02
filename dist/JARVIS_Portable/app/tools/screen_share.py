"""
JARVIS GOAT — Phase 2: Live Screen Sharing
Captures screen periodically and provides context to JARVIS.
Like Google Meet screen share — JARVIS sees what you see.

Features:
  - Capture screen every 10 seconds (configurable)
  - Send to vision model for context description
  - Store latest context for conversational awareness
  - Only processes when screen changes significantly
"""

import asyncio
import os
import io
import time
import base64
import threading
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    from PIL import Image
    import numpy as np
    _PIL = True
except ImportError:
    _PIL = False


VISION_MODEL = "qwen3-vl:235b-cloud"


class ScreenShare:
    """
    Live screen sharing — JARVIS sees your screen in real-time.
    Like a Google Meet screen share but for your AI assistant.
    """

    def __init__(self, ollama_client=None):
        self.ollama = ollama_client
        self.is_active = False
        self.capture_interval = 10  # seconds between captures
        self.current_context = ""  # Latest screen description
        self._last_screenshot = None  # Last captured screenshot (PIL Image)
        self._last_hash = None  # Hash of last screenshot for change detection
        self._task = None
        self._lock = threading.Lock()

    def set_ollama(self, client):
        """Set the Ollama client (can be set after init)."""
        self.ollama = client

    # ── Toggle ───────────────────────────────────────────────
    async def start(self) -> str:
        """Start live screen sharing."""
        if self.is_active:
            return "Screen sharing already on hai, Boss."

        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        self.is_active = True
        logger.info("Screen sharing started")

        # Start background capture loop
        self._task = asyncio.ensure_future(self._capture_loop())

        return "Screen sharing ON! Ab main aapki screen dekh sakta hoon, Boss."

    async def stop(self) -> str:
        """Stop live screen sharing."""
        self.is_active = False
        if self._task:
            self._task.cancel()
            self._task = None
        self.current_context = ""
        self._last_screenshot = None
        self._last_hash = None
        logger.info("Screen sharing stopped")
        return "Screen sharing OFF, Boss."

    # ── Capture Loop ─────────────────────────────────────────
    async def _capture_loop(self):
        """Background loop: capture and analyze screen periodically."""
        while self.is_active:
            try:
                await self._capture_and_analyze()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Screen share capture error: {e}")

            # Wait before next capture
            await asyncio.sleep(self.capture_interval)

    async def _capture_and_analyze(self):
        """Capture screenshot, check for changes, analyze if changed."""
        if not _PYAUTOGUI:
            return

        try:
            # Capture screenshot (scaled down for efficiency)
            screenshot = await asyncio.get_event_loop().run_in_executor(
                None, self._take_screenshot
            )

            if screenshot is None:
                return

            # Check if screen changed significantly
            current_hash = self._compute_hash(screenshot)
            if current_hash == self._last_hash:
                return  # No significant change

            self._last_hash = current_hash
            self._last_screenshot = screenshot

            # Analyze with vision model
            if self.ollama:
                context = await self._analyze_screen(screenshot)
                if context:
                    with self._lock:
                        self.current_context = context
                    logger.info(f"Screen context updated: {context[:80]}...")

        except Exception as e:
            logger.error(f"Screen capture error: {e}")

    def _take_screenshot(self) -> Optional[Image.Image]:
        """Take a screenshot (blocking, runs in executor)."""
        try:
            screenshot = pyautogui.screenshot()
            # Resize to reduce processing time (720p max)
            max_width = 1280
            if screenshot.width > max_width:
                ratio = max_width / screenshot.width
                new_size = (max_width, int(screenshot.height * ratio))
                screenshot = screenshot.resize(new_size, Image.LANCZOS)
            return screenshot
        except Exception as e:
            logger.error(f"Screenshot error: {e}")
            return None

    def _compute_hash(self, image: Image.Image) -> str:
        """Compute a perceptual hash of the image for change detection."""
        try:
            # Downscale to tiny size and compute average
            small = image.resize((16, 16)).convert('L')
            pixels = list(small.getdata())
            avg = sum(pixels) / len(pixels)
            # Binary hash based on above/below average
            bits = ''.join('1' if p > avg else '0' for p in pixels)
            return bits
        except Exception:
            return str(time.time())  # Fallback: always different

    async def _analyze_screen(self, screenshot: Image.Image) -> Optional[str]:
        """Send screenshot to vision model for context description."""
        try:
            # Convert to base64
            buf = io.BytesIO()
            screenshot.save(buf, format='JPEG', quality=75)
            img_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')

            prompt = (
                "You are JARVIS AI assistant analyzing the owner's screen. "
                "Describe what's on the screen in 1-2 concise sentences. "
                "Mention: the active application, what the user is working on, "
                "any visible text/content that's important. "
                "Be specific but brief. Use Hinglish. "
                "Do NOT use markdown or special characters."
            )

            response = await self.ollama.chat(
                messages=[{
                    "role": "user",
                    "content": prompt,
                    "images": [img_b64],
                }],
                system_prompt="Describe the user's screen concisely in Hinglish.",
                model=VISION_MODEL,
            )

            return response.strip() if response else None

        except Exception as e:
            logger.warning(f"Screen analysis failed: {e}")
            return None

    # ── Get Context ──────────────────────────────────────────
    def get_screen_context(self) -> str:
        """Get the latest screen context description."""
        with self._lock:
            return self.current_context

    # ── One-Shot Capture ─────────────────────────────────────
    @handle_errors(user_message="Screen capture mein problem, Boss.")
    async def capture_now(self) -> str:
        """Capture and analyze screen right now (one-shot)."""
        if not _PYAUTOGUI:
            return "pyautogui install karo."

        screenshot = await asyncio.get_event_loop().run_in_executor(
            None, self._take_screenshot
        )

        if screenshot is None:
            return "Screenshot nahi le paaye, Boss."

        if self.ollama:
            context = await self._analyze_screen(screenshot)
            if context:
                with self._lock:
                    self.current_context = context
                return f"Screen dekh li, Boss. {context}"

        return "Vision model available nahi hai screen analyze karne ke liye."

    @property
    def status(self) -> str:
        """Get screen share status."""
        if self.is_active:
            return f"ON — capturing every {self.capture_interval}s"
        return "OFF"
