"""
JARVIS GOAT — OCR (Optical Character Recognition)
Read text from images or screen using vision model (no Tesseract needed).
Falls back to multimodal AI model for text extraction when OCR libraries unavailable.
"""

import asyncio
import os
import tempfile
import base64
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
    _PIL = True
except ImportError:
    _PIL = False

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False


# Vision model: uses the same multimodal model as chat (passed via ollama_client)



class OCRReader:
    """Read text from images or screen captures using AI vision model."""

    @staticmethod
    @handle_errors(user_message="OCR mein problem, Boss.")
    async def read_from_screen(ollama_client=None) -> str:
        """Take a screenshot and extract text using vision model."""
        if not _PYAUTOGUI or not _PIL:
            return "pyautogui aur Pillow install karo, Boss."

        logger.info("OCR: Reading text from screen...")

        # Take screenshot
        screenshot = pyautogui.screenshot()

        # Try vision model first (most reliable)
        if ollama_client:
            text = await OCRReader._ocr_with_vision(screenshot, ollama_client)
            if text:
                return text

        # Try Tesseract as fallback
        text = await OCRReader._ocr_with_tesseract(screenshot)
        if text and text.strip():
            logger.info(f"OCR extracted {len(text)} characters")
            return f"Screen se ye text mila, Boss:\n{text[:2000]}"

        return "Screen se text read nahi ho paaya, Boss."

    @staticmethod
    @handle_errors(user_message="Image se text read karne mein problem, Boss.")
    async def read_from_image(image_path: str, ollama_client=None) -> str:
        """Extract text from an image file."""
        if not os.path.isfile(image_path):
            return f"Image file nahi mili: {image_path}"

        if not _PIL:
            return "Pillow install karo: pip install Pillow"

        logger.info(f"OCR: Reading from image: {image_path}")

        img = Image.open(image_path)

        # Try vision model first
        if ollama_client:
            text = await OCRReader._ocr_with_vision(img, ollama_client)
            if text:
                return text

        # Fallback to Tesseract
        text = await OCRReader._ocr_with_tesseract(img)
        if text and text.strip():
            return f"Image se ye text mila, Boss:\n{text[:2000]}"

        return "Image se text extract nahi ho paaya, Boss."

    @staticmethod
    async def _ocr_with_vision(image, ollama_client) -> Optional[str]:
        """Use AI vision model for OCR — works without Tesseract."""
        try:
            import io

            # Convert PIL Image to base64
            if hasattr(image, 'save'):
                buf = io.BytesIO()
                image.save(buf, format='JPEG', quality=90)
                img_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
            else:
                return None

            logger.info("OCR: Using vision model for text extraction...")

            prompt = (
                "Read ALL the text visible in this image. "
                "Extract every word, number, and symbol exactly as shown. "
                "Include text from buttons, labels, chat messages, notifications, "
                "file names, titles, and any other readable content. "
                "Output ONLY the extracted text, nothing else. "
                "Preserve the layout as much as possible. "
                "Do NOT describe the image, just extract the text."
            )

            response = await ollama_client.chat(
                messages=[{
                    "role": "user",
                    "content": prompt,
                    "images": [img_b64],
                }],
                system_prompt="You are an OCR system. Extract ALL text from images exactly as shown. Output only the text content.",
            )

            if response and len(response.strip()) > 5:
                logger.info(f"Vision OCR extracted {len(response)} characters")
                return f"Screen se ye text mila, Boss:\n{response[:3000]}"

            return None

        except Exception as e:
            logger.warning(f"Vision OCR failed: {e}")
            return None

    @staticmethod
    async def _ocr_with_tesseract(image) -> Optional[str]:
        """Use Tesseract OCR (requires pytesseract + Tesseract installed)."""
        try:
            import pytesseract
            text = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: pytesseract.image_to_string(image, lang="eng+hin")
            )
            return text.strip()
        except ImportError:
            logger.warning("pytesseract not installed — using vision model instead")
            return None
        except Exception as e:
            logger.error(f"Tesseract OCR error: {e}")
            return None

    @staticmethod
    @handle_errors(user_message="Screen region se text read karne mein problem, Boss.")
    async def read_from_region(x: int, y: int, width: int, height: int, ollama_client=None) -> str:
        """Extract text from a specific screen region."""
        if not _PYAUTOGUI or not _PIL:
            return "Dependencies not available"

        screenshot = pyautogui.screenshot(region=(x, y, width, height))

        # Try vision model first
        if ollama_client:
            text = await OCRReader._ocr_with_vision(screenshot, ollama_client)
            if text:
                return text

        text = await OCRReader._ocr_with_tesseract(screenshot)
        if text and text.strip():
            return f"Region se ye text mila:\n{text[:1000]}"
        return "Region se text nahi mila."
