"""
JARVIS GOAT — AI Image Generator
Uses free APIs for AI image generation with retry + fallback:
  - Pollinations.ai (free, no API key) for images
  - Multiple model fallbacks for reliability
"""

import asyncio
import os
import random
import time
import urllib.request
import urllib.parse
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors


class AIMediaGenerator:
    """Generate images using free AI APIs with retry and fallback."""

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.join(
            os.path.expanduser("~"), "Desktop", "JarvisMedia"
        )
        os.makedirs(self.base_dir, exist_ok=True)

    # ── Core download with retry ──────────────────────────────
    async def _download_with_retry(self, prompt: str, width: int, height: int, model: str) -> Optional[bytes]:
        """Try downloading image with retries and model fallback."""
        encoded_prompt = urllib.parse.quote(prompt)
        
        # Try different seeds and models as fallback
        attempts = [
            {"model": model, "seed": random.randint(1, 999999)},
            {"model": model, "seed": random.randint(1, 999999)},  # retry same model, diff seed
            {"model": "flux", "seed": random.randint(1, 999999)},  # fallback model
            {"model": "turbo", "seed": random.randint(1, 999999)},  # turbo fallback
        ]

        for i, attempt in enumerate(attempts):
            url = (
                f"https://image.pollinations.ai/prompt/{encoded_prompt}"
                f"?width={width}&height={height}"
                f"&model={attempt['model']}&nologo=true"
                f"&seed={attempt['seed']}"
            )

            try:
                if i > 0:
                    # Wait before retry (exponential backoff: 3s, 6s, 12s)
                    wait = 3 * (2 ** (i - 1))
                    logger.info(f"Retrying in {wait}s (attempt {i+1}/4, model={attempt['model']})...")
                    await asyncio.sleep(wait)

                logger.info(f"Downloading (attempt {i+1}/4, model={attempt['model']})...")
                
                # Run the blocking urllib call in a thread so it doesn't freeze JARVIS
                data = await asyncio.get_event_loop().run_in_executor(
                    None, self._fetch_url, url
                )

                if data and len(data) > 1000:
                    logger.info(f"Download OK: {len(data) // 1024} KB")
                    return data

            except Exception as e:
                logger.warning(f"Attempt {i+1}/4 failed: {e}")
                continue

        return None

    @staticmethod
    def _fetch_url(url: str) -> Optional[bytes]:
        """Blocking URL fetch — runs in thread executor."""
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response = urllib.request.urlopen(req, timeout=90)
        return response.read()

    # ── Image Generation ──────────────────────────────────────
    @handle_errors(user_message="Image generate karne mein problem aayi, Boss.")
    async def generate_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        model: str = "flux",
        filename: str = None,
    ) -> str:
        """
        Generate an AI image using Pollinations.ai (100% free, no API key).
        Has automatic retry with backoff and model fallback.
        """
        logger.info(f"Generating image: {prompt[:50]}...")

        # Generate filename
        if not filename:
            safe_prompt = "".join(c if c.isalnum() else "_" for c in prompt[:30])
            filename = f"jarvis_{safe_prompt}_{int(time.time()) % 10000}.png"

        filepath = os.path.join(self.base_dir, filename)

        # Download with retry
        data = await self._download_with_retry(prompt, width, height, model)

        if not data:
            return "Image generate nahi ho payi, Boss. Server busy hai, thodi der baad try karo."

        # Save file
        with open(filepath, 'wb') as f:
            f.write(data)

        file_size_kb = len(data) // 1024
        logger.info(f"Image saved: {filepath} ({file_size_kb} KB)")

        # Open the image
        try:
            os.startfile(filepath)
        except Exception:
            pass

        return f"Image bana di, Boss! ({file_size_kb} KB)\nPrompt: {prompt}\nPath: {filepath}"

    # ── Image Variations ──────────────────────────────────────
    @handle_errors(user_message="Image style change karne mein problem, Boss.")
    async def generate_styled_image(
        self,
        prompt: str,
        style: str = "realistic",
        filename: str = None,
    ) -> str:
        """
        Generate an AI image with a specific style.
        Styles: realistic, anime, oil_painting, watercolor, pixel_art,
                3d_render, cyberpunk, sketch, vintage, comic
        """
        style_prompts = {
            "realistic": "ultra realistic, photorealistic, detailed, 8k",
            "anime": "anime style, manga, Japanese animation, vibrant",
            "oil_painting": "oil painting style, textured brushstrokes, artistic",
            "watercolor": "watercolor painting, soft colors, flowing",
            "pixel_art": "pixel art style, retro, 8-bit, game art",
            "3d_render": "3D rendered, octane render, cinema 4D, realistic lighting",
            "cyberpunk": "cyberpunk style, neon lights, futuristic, dark city",
            "sketch": "pencil sketch, hand drawn, charcoal, detailed",
            "vintage": "vintage photography, retro, 1970s, film grain",
            "comic": "comic book style, bold outlines, pop art, colorful",
        }

        style_suffix = style_prompts.get(style.lower(), style)
        full_prompt = f"{prompt}, {style_suffix}"

        return await self.generate_image(full_prompt, filename=filename)

    # ── List generated media ──────────────────────────────────
    async def list_media(self) -> str:
        """List all generated media files."""
        if not os.path.isdir(self.base_dir):
            return "Koi media file nahi hai, Boss."

        files = [f for f in os.listdir(self.base_dir)
                 if os.path.isfile(os.path.join(self.base_dir, f))]

        if not files:
            return "Koi media file nahi hai, Boss."

        lines = []
        for f in files[-20:]:  # Show last 20
            size = os.path.getsize(os.path.join(self.base_dir, f)) // 1024
            lines.append(f"  {f} ({size} KB)")

        return f"Generated Media ({len(files)} files):\n" + "\n".join(lines)

    @staticmethod
    def list_styles() -> str:
        """Show available image styles."""
        styles = [
            "realistic — Ultra photorealistic",
            "anime — Japanese animation style",
            "oil_painting — Textured oil painting",
            "watercolor — Soft watercolor art",
            "pixel_art — Retro 8-bit game art",
            "3d_render — Cinema 4D / Octane quality",
            "cyberpunk — Neon futuristic",
            "sketch — Pencil sketch",
            "vintage — Retro film photography",
            "comic — Pop art / comic book",
        ]
        return "Available image styles:\n" + "\n".join(f"  {s}" for s in styles)
