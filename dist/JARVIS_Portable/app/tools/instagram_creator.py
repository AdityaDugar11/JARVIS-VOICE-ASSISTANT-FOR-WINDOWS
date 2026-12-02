"""
JARVIS GOAT — Phase 7: Instagram Content Creator
Create Instagram reels, carousel posts, caption generation,
and automated posting via browser automation.
"""

import asyncio
import json
import os
import random
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict

from utils.logger import logger

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    _PIL = True
except ImportError:
    _PIL = False

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False

DATA_DIR = Path(__file__).parent.parent / "data"
CONTENT_DIR = DATA_DIR / "instagram"
REELS_DIR = CONTENT_DIR / "reels"
CAROUSEL_DIR = CONTENT_DIR / "carousels"
CAPTIONS_FILE = CONTENT_DIR / "captions.json"

for d in [CONTENT_DIR, REELS_DIR, CAROUSEL_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Template configs for different reel styles ──
REEL_STYLES = {
    "motivation": {
        "bg_colors": ["#1a1a2e", "#16213e", "#0f3460"],
        "text_color": "#e94560",
        "accent": "#00d2ff",
        "font_size": 60,
        "music_vibe": "uplifting",
    },
    "tech": {
        "bg_colors": ["#0d1117", "#161b22", "#21262d"],
        "text_color": "#58a6ff",
        "accent": "#7ee787",
        "font_size": 55,
        "music_vibe": "electronic",
    },
    "coding": {
        "bg_colors": ["#1e1e1e", "#252526", "#2d2d30"],
        "text_color": "#4ec9b0",
        "accent": "#dcdcaa",
        "font_size": 50,
        "music_vibe": "lofi",
    },
    "fact": {
        "bg_colors": ["#0a0a23", "#1b1b32", "#2a2a4a"],
        "text_color": "#f5f5f5",
        "accent": "#ffc107",
        "font_size": 58,
        "music_vibe": "dramatic",
    },
    "tips": {
        "bg_colors": ["#1a0a2e", "#2d1b69", "#5b21b6"],
        "text_color": "#f0abfc",
        "accent": "#a78bfa",
        "font_size": 55,
        "music_vibe": "chill",
    },
}

# ── Hashtag templates ──
HASHTAG_TEMPLATES = {
    "tech": "#tech #programming #coding #developer #software #ai #ml #python #innovation #startup",
    "motivation": "#motivation #hustle #grind #success #mindset #growth #discipline #focus #goals #ambition",
    "coding": "#code #coder #programming #developer #webdev #python #javascript #100daysofcode #learntocode",
    "ai": "#ai #artificialintelligence #machinelearning #deeplearning #chatgpt #gemini #openai #tech",
    "tips": "#tips #hacks #lifehacks #techtips #productivity #efficiency #howto #tutorial",
    "fact": "#fact #didyouknow #knowledge #science #interesting #amazing #viral #trending",
}


class InstagramCreator:
    """
    Create Instagram content — text reels, carousel posts,
    caption generation, and hashtag suggestions.
    """

    def __init__(self):
        self._captions = self._load_captions()
        self._ollama = None
        logger.info("Instagram Creator initialized")

    def set_ollama(self, ollama):
        self._ollama = ollama

    def _load_captions(self) -> list:
        if CAPTIONS_FILE.exists():
            try:
                with open(CAPTIONS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def _save_captions(self):
        try:
            with open(CAPTIONS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._captions[-200:], f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    # ── TEXT REEL CREATOR ──
    # ══════════════════════════════════════════════════════════
    def create_text_reel(self, text_slides: List[str],
                         style: str = "tech",
                         title: str = "reel") -> str:
        """
        Create a text-based reel (series of images that can be
        stitched into a video). Each slide becomes one frame.

        Args:
            text_slides: List of text strings (one per slide)
            style: Visual style (tech, motivation, coding, fact, tips)
            title: Filename prefix

        Returns:
            Path to output video or folder of frames
        """
        if not _PIL:
            return "PIL install karo: pip install Pillow"

        style_config = REEL_STYLES.get(style, REEL_STYLES["tech"])
        reel_dir = REELS_DIR / f"{title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        reel_dir.mkdir(parents=True, exist_ok=True)

        frames = []
        # Reel dimensions: 1080x1920 (9:16 vertical)
        W, H = 1080, 1920

        for i, slide_text in enumerate(text_slides):
            img = self._create_slide(slide_text, W, H, style_config, i, len(text_slides))
            frame_path = reel_dir / f"frame_{i:03d}.png"
            img.save(str(frame_path), "PNG")
            frames.append(str(frame_path))
            logger.info(f"Created frame {i+1}/{len(text_slides)}: {frame_path}")

        # Try to stitch into video using ffmpeg
        video_path = self._stitch_frames_to_video(frames, reel_dir, title)

        if video_path:
            return (
                f"🎬 Reel created!\n"
                f"  Video: {video_path}\n"
                f"  Frames: {len(frames)}\n"
                f"  Style: {style}\n"
                f"  Ready to upload on Instagram!"
            )
        else:
            return (
                f"🎬 Reel frames created!\n"
                f"  Folder: {reel_dir}\n"
                f"  Frames: {len(frames)}\n"
                f"  Style: {style}\n"
                f"  ffmpeg not found — manually import frames into CapCut/InShot"
            )

    def _create_slide(self, text: str, W: int, H: int,
                      style: dict, index: int, total: int) -> 'Image':
        """Create a single reel slide with text overlay."""
        from PIL import Image, ImageDraw, ImageFont, ImageFilter

        # Create gradient background
        bg_color = style["bg_colors"][index % len(style["bg_colors"])]
        img = Image.new("RGB", (W, H), bg_color)
        draw = ImageDraw.Draw(img)

        # Add decorative elements
        accent = style["accent"]
        # Top accent line
        draw.rectangle([0, 0, W, 6], fill=accent)
        # Bottom accent line
        draw.rectangle([0, H - 6, W, H], fill=accent)
        # Side accent dots
        for y in range(100, H - 100, 120):
            draw.ellipse([30, y, 40, y + 10], fill=accent)
            draw.ellipse([W - 40, y, W - 30, y + 10], fill=accent)

        # Draw slide number indicator
        indicator_y = H - 80
        dot_spacing = 30
        total_width = (total - 1) * dot_spacing
        start_x = (W - total_width) // 2
        for j in range(total):
            x = start_x + j * dot_spacing
            color = accent if j == index else "#555555"
            radius = 8 if j == index else 5
            draw.ellipse([x - radius, indicator_y - radius,
                          x + radius, indicator_y + radius], fill=color)

        # Draw text — word-wrapped
        font_size = style["font_size"]
        text_color = style["text_color"]

        # Try to load a good font, fallback to default
        font = None
        font_paths = [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
        ]
        for fp in font_paths:
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except Exception:
                continue
        if font is None:
            font = ImageFont.load_default()

        # Word wrap text
        lines = self._wrap_text(text, font, W - 160, draw)

        # Calculate total text height
        line_height = font_size + 15
        total_text_height = len(lines) * line_height
        start_y = (H - total_text_height) // 2

        # Draw each line centered
        for li, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            x = (W - tw) // 2
            y = start_y + li * line_height

            # Text shadow
            draw.text((x + 2, y + 2), line, fill="#000000", font=font)
            # Main text
            draw.text((x, y), line, fill=text_color, font=font)

        # Watermark
        try:
            small_font = ImageFont.truetype(font_paths[0], 24)
        except Exception:
            small_font = ImageFont.load_default()
        draw.text((W - 200, H - 40), "@adityadugar", fill="#666666", font=small_font)

        return img

    def _wrap_text(self, text: str, font, max_width: int, draw) -> list:
        """Word-wrap text to fit within max_width."""
        words = text.split()
        lines = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def _stitch_frames_to_video(self, frames: list, out_dir: Path,
                                 title: str) -> Optional[str]:
        """Stitch frames into an MP4 video using ffmpeg."""
        try:
            output = str(out_dir / f"{title}.mp4")
            # Each frame shown for 3 seconds
            cmd = [
                "ffmpeg", "-y",
                "-framerate", "1/3",  # 3 seconds per frame
                "-i", str(out_dir / "frame_%03d.png"),
                "-c:v", "libx264",
                "-r", "30",
                "-pix_fmt", "yuv420p",
                "-vf", "scale=1080:1920",
                output
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30,
                creationflags=0x08000000,
            )
            if result.returncode == 0 and os.path.exists(output):
                return output
        except FileNotFoundError:
            logger.info("ffmpeg not found — frames saved as images")
        except Exception as e:
            logger.warning(f"Video stitch error: {e}")
        return None

    # ══════════════════════════════════════════════════════════
    # ── CAROUSEL CREATOR ──
    # ══════════════════════════════════════════════════════════
    def create_carousel(self, slides: List[str],
                        style: str = "tech",
                        title: str = "carousel") -> str:
        """
        Create an Instagram carousel (series of square images).

        Args:
            slides: List of text strings per slide
            style: Visual style
            title: Filename prefix

        Returns:
            Path to carousel folder
        """
        if not _PIL:
            return "PIL install karo: pip install Pillow"

        style_config = REEL_STYLES.get(style, REEL_STYLES["tech"])
        carousel_dir = CAROUSEL_DIR / f"{title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        carousel_dir.mkdir(parents=True, exist_ok=True)

        # Carousel dimensions: 1080x1080 (1:1 square)
        W, H = 1080, 1080

        for i, slide_text in enumerate(slides):
            img = self._create_slide(slide_text, W, H, style_config, i, len(slides))
            img_path = carousel_dir / f"slide_{i+1:02d}.png"
            img.save(str(img_path), "PNG")
            logger.info(f"Carousel slide {i+1}/{len(slides)} created")

        return (
            f"📸 Carousel created!\n"
            f"  Folder: {carousel_dir}\n"
            f"  Slides: {len(slides)}\n"
            f"  Style: {style}\n"
            f"  Ready to upload on Instagram!"
        )

    # ══════════════════════════════════════════════════════════
    # ── CAPTION + HASHTAG GENERATOR ──
    # ══════════════════════════════════════════════════════════
    async def generate_caption(self, topic: str, style: str = "engaging",
                                niche: str = "tech") -> str:
        """Generate Instagram caption with hashtags."""
        if not self._ollama:
            return "LLM not available for caption generation."

        prompt = f"""Generate an engaging Instagram caption about: {topic}

Style: {style}
Niche: {niche}

Requirements:
- Start with a hook/attention grabber (emoji + bold statement)
- Body: 2-3 short, punchy lines
- Call to action: Ask a question or encourage engagement
- Add 5-8 relevant emojis throughout
- End with a line break and 20 relevant hashtags
- Keep it under 200 words total
- Make it viral-worthy and shareable

Output ONLY the caption text, nothing else."""

        try:
            caption = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are a viral Instagram content creator who writes engaging captions that get high engagement.",
            )

            if caption:
                # Add niche hashtags if not present
                hashtags = HASHTAG_TEMPLATES.get(niche, HASHTAG_TEMPLATES["tech"])
                if "#" not in caption[-100:]:
                    caption += f"\n\n{hashtags}"

                # Save caption
                self._captions.append({
                    "topic": topic,
                    "caption": caption,
                    "date": datetime.now().strftime("%Y-%m-%d"),
                })
                self._save_captions()

                return f"📝 Caption Generated:\n\n{caption}"
            return "Caption generate nahi ho payi."
        except Exception as e:
            return f"Caption generation error: {e}"

    async def generate_reel_script(self, topic: str,
                                    duration_sec: int = 30,
                                    style: str = "tech") -> str:
        """Generate a reel script (slides) from a topic using LLM."""
        if not self._ollama:
            return "LLM not available for script generation."

        num_slides = max(3, duration_sec // 3)  # ~3 sec per slide

        prompt = f"""Create a {duration_sec}-second Instagram reel script about: {topic}

Break it into exactly {num_slides} slides.
Each slide should have 1-2 IMPACTFUL sentences (max 15 words per slide).
Make it scroll-stopping and viral-worthy.

Style: {style}
Format: One slide per line, numbered.

Example format:
1. Did you know AI can write code faster than humans?
2. Tools like Copilot and Cursor are changing everything
3. Junior devs are being replaced... or are they?
4. The truth: AI makes good devs GREAT.
5. Follow for more AI insights 🔥

Output ONLY the numbered slides, nothing else."""

        try:
            script = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are a viral Instagram reel content creator.",
            )
            if script:
                # Parse slides
                slides = []
                for line in script.strip().split("\n"):
                    line = line.strip()
                    if line and line[0].isdigit():
                        # Remove numbering
                        text = line.split(".", 1)[-1].strip() if "." in line else line
                        if text:
                            slides.append(text)

                if slides:
                    # Auto-create the reel
                    result = self.create_text_reel(slides, style=style, title=topic.replace(" ", "_")[:20])
                    return f"📝 Script ({len(slides)} slides):\n" + "\n".join(
                        f"  {i+1}. {s}" for i, s in enumerate(slides)
                    ) + f"\n\n{result}"

                return f"📝 Reel Script:\n{script}"
            return "Script generate nahi ho payi."
        except Exception as e:
            return f"Script generation error: {e}"

    def get_hashtags(self, niche: str = "tech") -> str:
        """Get hashtag suggestions for a niche."""
        niche_lower = niche.lower()
        for key, tags in HASHTAG_TEMPLATES.items():
            if key in niche_lower or niche_lower in key:
                return f"#{niche} Hashtags:\n{tags}"

        # Combine relevant ones
        all_tags = " ".join(random.sample(list(HASHTAG_TEMPLATES.values()), 3))
        return f"🏷️ Mixed Hashtags:\n{all_tags}"

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> str:
        """Get content creation status."""
        reels = len(list(REELS_DIR.glob("*/"))) if REELS_DIR.exists() else 0
        carousels = len(list(CAROUSEL_DIR.glob("*/"))) if CAROUSEL_DIR.exists() else 0
        captions = len(self._captions)

        return (
            f"🎬 Instagram Creator Status:\n"
            f"  Reels created: {reels}\n"
            f"  Carousels created: {carousels}\n"
            f"  Captions saved: {captions}\n"
            f"  Output: {CONTENT_DIR}"
        )
