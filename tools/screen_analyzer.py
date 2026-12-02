"""
JARVIS GOAT — Screen Analyzer & Translator
Captures screen, analyzes with multimodal model, translates content.
Uses the same Ollama model for both text and vision (gemma4 is multimodal).
"""

import asyncio
import base64
import os
import time
import httpx
from pathlib import Path
from datetime import datetime
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


class ScreenAnalyzer:
    """Analyze screen content using Ollama multimodal model (gemma4 supports vision)."""

    def __init__(
        self,
        ollama_host: str = "http://localhost:11434",
        vision_model: str = "gemma4:31b-cloud",
        fallback_model: str = "gemma4:31b-cloud",
    ):
        self.ollama_host = ollama_host.rstrip("/")
        # Use same model for vision — gemma4 is multimodal (text + images)
        self.vision_model = vision_model
        self.fallback_model = fallback_model
        self._client = httpx.AsyncClient(timeout=180)
        self.screenshot_dir = os.path.join(
            os.path.expanduser("~"), "Desktop", "JARVIS GOAT", "screenshots"
        )
        os.makedirs(self.screenshot_dir, exist_ok=True)

    def _take_screenshot(self) -> str:
        """Take a screenshot and return the file path."""
        if not _PYAUTOGUI:
            raise RuntimeError("pyautogui not installed")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.screenshot_dir, f"screen_{timestamp}.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        logger.info(f"Screenshot captured: {path}")
        return path

    def _image_to_base64(self, image_path: str) -> str:
        """Convert image file to base64 string."""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    async def _ask_vision_model(self, image_base64: str, prompt: str) -> str:
        """Send image + prompt to Ollama model (same model handles both text and vision)."""
        payload = {
            "model": self.vision_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_base64],
                }
            ],
            "stream": False,
        }

        # Try /api/chat first, retry once on transient errors
        for attempt in range(2):
            try:
                resp = await self._client.post(
                    f"{self.ollama_host}/api/chat",
                    json=payload,
                )
                resp.raise_for_status()
                content = resp.json().get("message", {}).get("content", "")
                return content.strip()
            except httpx.HTTPStatusError as e:
                status = e.response.status_code
                if status == 410 and attempt == 0:
                    logger.warning("Model context expired (410), retrying...")
                    await asyncio.sleep(2)
                    continue
                logger.error(f"Vision request HTTP error ({status}): {e}")
                return f"Screen analyze karne mein error aaya (HTTP {status}), Boss."
            except Exception as e:
                logger.error(f"Vision model error: {e}")
                if attempt == 0:
                    await asyncio.sleep(1)
                    continue
                return f"Screen analyze karne mein error aaya, Boss: {e}"

        return "Vision model se response nahi mila, Boss."

    @handle_errors(user_message="Screen analyze karne mein problem, Boss.")
    async def analyze_screen(self, prompt: str = None) -> str:
        """
        Capture current screen and analyze it with vision model.
        Returns the analysis text.
        """
        # Take screenshot
        screenshot_path = self._take_screenshot()
        image_b64 = self._image_to_base64(screenshot_path)

        # Default prompt
        if not prompt:
            prompt = "Describe what you see on this screen in detail. What application is open? What content is visible?"

        logger.info(f"Analyzing screen with vision model: {self.vision_model}")
        result = await self._ask_vision_model(image_b64, prompt)

        return result

    @handle_errors(user_message="Translation mein problem aayi, Boss.")
    async def translate_screen(self, target_language: str = "Hindi") -> str:
        """
        Capture screen, read all text via vision model, translate it,
        and write the translation into a Word document.
        """
        # Take screenshot
        screenshot_path = self._take_screenshot()
        image_b64 = self._image_to_base64(screenshot_path)

        # Ask vision model to extract and translate text
        prompt = (
            f"Read ALL the text visible on this screen carefully. "
            f"Then translate ALL of it into {target_language}. "
            f"Output ONLY the translated text, maintaining the same structure. "
            f"Do not add any explanations."
        )

        logger.info(f"Translating screen content to {target_language}")
        translated = await self._ask_vision_model(image_b64, prompt)

        if not translated:
            return "Screen se text padhne mein problem aayi, Boss."

        # Write translation to a Word document
        doc_path = await self._write_to_word(translated, target_language)

        return f"Screen ka content {target_language} mein translate kar diya aur Word mein likh diya: {doc_path}"

    async def _write_to_word(self, content: str, language: str) -> str:
        """Write translated content to a Word document and open it."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        doc_dir = os.path.join(
            os.path.expanduser("~"), "Desktop", "JarvisTranslations"
        )
        os.makedirs(doc_dir, exist_ok=True)

        # Try docx first, fall back to txt
        try:
            from docx import Document
            doc = Document()
            doc.add_heading(f"Translation to {language}", level=1)
            doc.add_paragraph(f"Translated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            doc.add_paragraph("")

            for para in content.split("\n"):
                if para.strip():
                    doc.add_paragraph(para)

            doc_path = os.path.join(doc_dir, f"translation_{timestamp}.docx")
            doc.save(doc_path)
        except ImportError:
            # Fallback: save as text file
            doc_path = os.path.join(doc_dir, f"translation_{timestamp}.txt")
            with open(doc_path, "w", encoding="utf-8") as f:
                f.write(f"Translation to {language}\n")
                f.write(f"Translated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
                f.write(content)

        # Open the document
        os.startfile(doc_path)
        logger.info(f"Translation saved and opened: {doc_path}")
        return doc_path

    @handle_errors(user_message="Screen describe karne mein problem, Boss.")
    async def describe_screen(self) -> str:
        """Quick description of what's currently on screen."""
        return await self.analyze_screen(
            "What is currently displayed on this screen? "
            "Give a brief, conversational summary in 2-3 sentences."
        )

    @handle_errors(user_message="Screen se text read karne mein problem, Boss.")
    async def read_screen_text(self) -> str:
        """Extract all readable text from the current screen."""
        return await self.analyze_screen(
            "Extract and list ALL readable text from this screenshot. "
            "Maintain the layout structure. Output only the text."
        )

    async def close(self):
        """Cleanup."""
        await self._client.aclose()
