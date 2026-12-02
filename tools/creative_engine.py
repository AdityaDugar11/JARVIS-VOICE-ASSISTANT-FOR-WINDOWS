"""
JARVIS GOAT — Phase 7: Creative Content Generator
Thumbnail creation, social media posts, background removal,
and image editing via voice commands.
"""

import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from utils.logger import logger

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
    _PIL = True
except ImportError:
    _PIL = False

DATA_DIR = Path(__file__).parent.parent / "data"
CREATIVE_DIR = DATA_DIR / "creative"
THUMBNAIL_DIR = CREATIVE_DIR / "thumbnails"
SOCIAL_DIR = CREATIVE_DIR / "social_posts"

for d in [CREATIVE_DIR, THUMBNAIL_DIR, SOCIAL_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Style presets ──
THUMBNAIL_STYLES = {
    "youtube": {"w": 1280, "h": 720, "bg": "#1a1a2e", "text_color": "#ffffff", "accent": "#ff0000"},
    "twitter": {"w": 1200, "h": 675, "bg": "#15202b", "text_color": "#ffffff", "accent": "#1da1f2"},
    "linkedin": {"w": 1200, "h": 628, "bg": "#0a0f1e", "text_color": "#ffffff", "accent": "#0077b5"},
    "blog": {"w": 1200, "h": 630, "bg": "#1e1e2e", "text_color": "#cdd6f4", "accent": "#89b4fa"},
}


class CreativeEngine:
    """
    Visual content creation — thumbnails, social media posts,
    background removal, and image filters.
    """

    def __init__(self):
        self._ollama = None
        logger.info("Creative Engine initialized")

    def set_ollama(self, ollama):
        self._ollama = ollama

    # ══════════════════════════════════════════════════════════
    # ── THUMBNAIL GENERATOR ──
    # ══════════════════════════════════════════════════════════
    def create_thumbnail(self, title: str, subtitle: str = "",
                         style: str = "youtube",
                         emoji: str = "🚀") -> str:
        """
        Create a thumbnail image.

        Args:
            title: Main text (large, bold)
            subtitle: Secondary text (smaller)
            style: Platform style (youtube, twitter, linkedin, blog)
            emoji: Emoji to display prominently
        """
        if not _PIL:
            return "PIL install karo: pip install Pillow"

        preset = THUMBNAIL_STYLES.get(style, THUMBNAIL_STYLES["youtube"])
        W, H = preset["w"], preset["h"]

        img = Image.new("RGB", (W, H), preset["bg"])
        draw = ImageDraw.Draw(img)

        # Decorative gradient effect
        accent = preset["accent"]
        for i in range(H):
            opacity = int(40 * (i / H))
            r, g, b = int(accent[1:3], 16), int(accent[3:5], 16), int(accent[5:7], 16)
            draw.line([(0, i), (W, i)],
                      fill=(r, g, b, opacity) if img.mode == "RGBA" else
                      (min(255, r + opacity), min(255, g + opacity), min(255, b + opacity)))

        # Accent bar at top
        draw.rectangle([0, 0, W, 8], fill=accent)

        # Load fonts
        font_path = "C:/Windows/Fonts/segoeui.ttf"
        bold_path = "C:/Windows/Fonts/segoeuib.ttf"
        try:
            title_font = ImageFont.truetype(bold_path, 72)
            sub_font = ImageFont.truetype(font_path, 36)
            emoji_font = ImageFont.truetype(font_path, 120)
        except Exception:
            title_font = ImageFont.load_default()
            sub_font = title_font
            emoji_font = title_font

        # Draw emoji
        draw.text((W - 200, 50), emoji, font=emoji_font, fill=accent)

        # Draw title (word-wrapped)
        lines = []
        words = title.split()
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            bbox = draw.textbbox((0, 0), test, font=title_font)
            if bbox[2] - bbox[0] <= W - 160:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        y_start = H // 2 - len(lines) * 45
        for i, line in enumerate(lines):
            y = y_start + i * 90
            # Shadow
            draw.text((82, y + 2), line, fill="#000000", font=title_font)
            # Main text
            draw.text((80, y), line, fill=preset["text_color"], font=title_font)

        # Draw subtitle
        if subtitle:
            sub_y = y_start + len(lines) * 90 + 20
            draw.text((80, sub_y), subtitle, fill=accent, font=sub_font)

        # Watermark
        try:
            wm_font = ImageFont.truetype(font_path, 22)
        except Exception:
            wm_font = ImageFont.load_default()
        draw.text((W - 220, H - 40), "@adityadugar", fill="#555555", font=wm_font)

        # Save
        filename = f"thumb_{style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = THUMBNAIL_DIR / filename
        img.save(str(filepath), "PNG")

        return (
            f"🖼️ Thumbnail created!\n"
            f"  File: {filepath}\n"
            f"  Size: {W}x{H}\n"
            f"  Style: {style}"
        )

    # ══════════════════════════════════════════════════════════
    # ── SOCIAL MEDIA POST CREATOR ──
    # ══════════════════════════════════════════════════════════
    def create_social_post(self, text: str, platform: str = "instagram",
                           bg_color: str = "#1a1a2e") -> str:
        """
        Create a social media post image with text.

        Args:
            text: Post text content
            platform: instagram, twitter, linkedin
            bg_color: Background color hex
        """
        if not _PIL:
            return "PIL install karo: pip install Pillow"

        sizes = {
            "instagram": (1080, 1080),
            "twitter": (1200, 675),
            "linkedin": (1200, 628),
            "story": (1080, 1920),
        }
        W, H = sizes.get(platform, (1080, 1080))

        img = Image.new("RGB", (W, H), bg_color)
        draw = ImageDraw.Draw(img)

        # Decorative corners
        corner_size = 60
        draw.rectangle([0, 0, corner_size, 6], fill="#e94560")
        draw.rectangle([0, 0, 6, corner_size], fill="#e94560")
        draw.rectangle([W - corner_size, H - 6, W, H], fill="#e94560")
        draw.rectangle([W - 6, H - corner_size, W, H], fill="#e94560")

        # Load font
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 48)
        except Exception:
            font = ImageFont.load_default()

        # Word-wrap and center text
        lines = []
        words = text.split()
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= W - 160:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        line_height = 65
        total_h = len(lines) * line_height
        y_start = (H - total_h) // 2

        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            x = (W - tw) // 2
            y = y_start + i * line_height
            draw.text((x, y), line, fill="#f5f5f5", font=font)

        filename = f"post_{platform}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = SOCIAL_DIR / filename
        img.save(str(filepath), "PNG")

        return (
            f"📱 Social post created!\n"
            f"  File: {filepath}\n"
            f"  Platform: {platform}\n"
            f"  Size: {W}x{H}"
        )

    # ══════════════════════════════════════════════════════════
    # ── IMAGE EDITING ──
    # ══════════════════════════════════════════════════════════
    def remove_background(self, image_path: str) -> str:
        """Remove background from an image using rembg."""
        try:
            from rembg import remove
            input_path = Path(image_path)
            if not input_path.exists():
                return f"File not found: {image_path}"

            with open(input_path, "rb") as f:
                data = f.read()
            output = remove(data)

            out_path = input_path.parent / f"{input_path.stem}_nobg.png"
            with open(out_path, "wb") as f:
                f.write(output)

            return f"🖼️ Background removed!\n  Output: {out_path}"
        except ImportError:
            return "rembg install karo: pip install rembg"
        except Exception as e:
            return f"Background removal error: {e}"

    def apply_filter(self, image_path: str, filter_name: str = "blur") -> str:
        """Apply a filter to an image."""
        if not _PIL:
            return "PIL install karo: pip install Pillow"

        try:
            img = Image.open(image_path)
        except Exception:
            return f"Image open nahi ho payi: {image_path}"

        filters = {
            "blur": lambda i: i.filter(ImageFilter.GaussianBlur(5)),
            "sharpen": lambda i: i.filter(ImageFilter.SHARPEN),
            "edge": lambda i: i.filter(ImageFilter.FIND_EDGES),
            "emboss": lambda i: i.filter(ImageFilter.EMBOSS),
            "contour": lambda i: i.filter(ImageFilter.CONTOUR),
            "bright": lambda i: ImageEnhance.Brightness(i).enhance(1.3),
            "dark": lambda i: ImageEnhance.Brightness(i).enhance(0.7),
            "contrast": lambda i: ImageEnhance.Contrast(i).enhance(1.5),
            "bw": lambda i: i.convert("L").convert("RGB"),
            "sepia": lambda i: CreativeEngine._apply_sepia(i),
        }

        fn = filters.get(filter_name.lower())
        if not fn:
            available = ", ".join(filters.keys())
            return f"Filter '{filter_name}' nahi mila. Available: {available}"

        result = fn(img)
        out_path = Path(image_path)
        out_file = out_path.parent / f"{out_path.stem}_{filter_name}{out_path.suffix}"
        result.save(str(out_file))

        return f"🖼️ Filter '{filter_name}' applied!\n  Output: {out_file}"

    @staticmethod
    def _apply_sepia(img: 'Image') -> 'Image':
        """Apply sepia tone to image."""
        from PIL import Image
        gray = img.convert("L")
        sepia = Image.merge("RGB", (
            gray.point(lambda p: min(255, int(p * 1.2))),
            gray.point(lambda p: min(255, int(p * 1.0))),
            gray.point(lambda p: min(255, int(p * 0.8))),
        ))
        return sepia

    def resize_image(self, image_path: str, width: int, height: int) -> str:
        """Resize an image."""
        if not _PIL:
            return "PIL install karo."
        try:
            img = Image.open(image_path)
            resized = img.resize((width, height), Image.LANCZOS)
            out_path = Path(image_path)
            out_file = out_path.parent / f"{out_path.stem}_{width}x{height}{out_path.suffix}"
            resized.save(str(out_file))
            return f"🖼️ Image resized to {width}x{height}\n  Output: {out_file}"
        except Exception as e:
            return f"Resize error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> str:
        """Get creative engine status."""
        thumbs = len(list(THUMBNAIL_DIR.glob("*.png"))) if THUMBNAIL_DIR.exists() else 0
        posts = len(list(SOCIAL_DIR.glob("*.png"))) if SOCIAL_DIR.exists() else 0

        return (
            f"🎨 Creative Engine Status:\n"
            f"  Thumbnails: {thumbs}\n"
            f"  Social posts: {posts}\n"
            f"  Output: {CREATIVE_DIR}"
        )
