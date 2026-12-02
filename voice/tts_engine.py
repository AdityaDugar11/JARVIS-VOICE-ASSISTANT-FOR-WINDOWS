"""
JARVIS GOAT — Text-to-Speech Engine
Uses Microsoft Edge TTS for natural human-like voice.
Supports Hindi & English with auto-detection.
"""

import asyncio
import os
import uuid
import tempfile
from pathlib import Path
from typing import Optional

from utils.logger import logger
from utils.error_handler import TTSError, handle_errors

try:
    import edge_tts
    _EDGE_TTS_AVAILABLE = True
except ImportError:
    _EDGE_TTS_AVAILABLE = False
    logger.warning("edge-tts not installed. Run: pip install edge-tts")

try:
    import pygame
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    _PYGAME_AVAILABLE = True
except Exception:
    _PYGAME_AVAILABLE = False
    logger.warning("pygame not available for audio playback. Run: pip install pygame")


class TTSEngine:
    """Edge TTS text-to-speech with auto language detection."""

    def __init__(
        self,
        voice_hindi: str = "hi-IN-MadhurNeural",
        voice_english: str = "en-IN-PrabhatNeural",  # Indian English — reads Hindi+English both
        rate: str = "+0%",
        temp_dir: Path = None,
    ):
        self.voice_hindi = voice_hindi
        self.voice_english = voice_english
        self.rate = rate
        self.temp_dir = temp_dir or Path(tempfile.gettempdir())
        self.temp_dir.mkdir(exist_ok=True)
        self._speaking = False
        logger.info(
            f"TTS Engine initialized — hindi={voice_hindi}, "
            f"english={voice_english}, rate={rate}"
        )

    # ── Text Cleaning ─────────────────────────────────────────
    @staticmethod
    def _transliterate_hindi(text: str) -> str:
        """
        Convert Devanagari (Hindi) script to romanized Hindi.
        e.g., 'कृपया' → 'kripaya', 'बताइए' → 'bataiye'
        This lets the en-IN English voice read Hindi text naturally.
        """
        import re

        # Check if text has any Devanagari characters
        if not re.search(r'[\u0900-\u097F]', text):
            return text

        # Vowels (independent form)
        vowels = {
            'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo',
            'ऋ': 'ri', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au', 'अं': 'an',
            'अः': 'ah',
        }

        # Consonants
        consonants = {
            'क': 'ka', 'ख': 'kha', 'ग': 'ga', 'घ': 'gha', 'ङ': 'nga',
            'च': 'cha', 'छ': 'chha', 'ज': 'ja', 'झ': 'jha', 'ञ': 'nya',
            'ट': 'ta', 'ठ': 'tha', 'ड': 'da', 'ढ': 'dha', 'ण': 'na',
            'त': 'ta', 'थ': 'tha', 'द': 'da', 'ध': 'dha', 'न': 'na',
            'प': 'pa', 'फ': 'pha', 'ब': 'ba', 'भ': 'bha', 'म': 'ma',
            'य': 'ya', 'र': 'ra', 'ल': 'la', 'व': 'va', 'श': 'sha',
            'ष': 'sha', 'स': 'sa', 'ह': 'ha',
            'क्ष': 'ksha', 'त्र': 'tra', 'ज्ञ': 'gya',
            'ड़': 'da', 'ढ़': 'dha', 'फ़': 'fa', 'ज़': 'za', 'ऩ': 'na',
        }

        # Vowel marks (matras) - modify the inherent 'a' of consonant
        matras = {
            '\u093e': 'aa',   # ा
            '\u093f': 'i',    # ि
            '\u0940': 'ee',   # ी
            '\u0941': 'u',    # ु
            '\u0942': 'oo',   # ू
            '\u0943': 'ri',   # ृ
            '\u0947': 'e',    # े
            '\u0948': 'ai',   # ै
            '\u094b': 'o',    # ो
            '\u094c': 'au',   # ौ
        }

        # Special marks
        halant = '\u094d'  # ्  (virama - removes inherent 'a')
        anusvara = '\u0902'  # ं
        visarga = '\u0903'   # ः
        chandrabindu = '\u0901'  # ँ
        nukta = '\u093c'     # ़

        result = []
        i = 0
        chars = list(text)

        while i < len(chars):
            ch = chars[i]

            # Not Devanagari — keep as-is
            if not ('\u0900' <= ch <= '\u097F'):
                result.append(ch)
                i += 1
                continue

            # Anusvara
            if ch == anusvara:
                result.append('n')
                i += 1
                continue

            # Visarga
            if ch == visarga:
                result.append('h')
                i += 1
                continue

            # Chandrabindu
            if ch == chandrabindu:
                result.append('n')
                i += 1
                continue

            # Nukta — skip (already handled by compound chars)
            if ch == nukta:
                i += 1
                continue

            # Halant — skip (handled below with consonants)
            if ch == halant:
                i += 1
                continue

            # Matra (vowel sign)
            if ch in matras:
                result.append(matras[ch])
                i += 1
                continue

            # Independent vowel
            if ch in vowels:
                result.append(vowels[ch])
                i += 1
                continue

            # Consonant
            if ch in consonants:
                base = consonants[ch]
                # Remove the inherent 'a' to get just the consonant sound
                consonant_only = base[:-1] if base.endswith('a') and len(base) > 1 else base

                i += 1

                # Check what follows
                if i < len(chars):
                    next_ch = chars[i]

                    # Halant (virama) → no inherent vowel
                    if next_ch == halant:
                        result.append(consonant_only)
                        i += 1
                        continue

                    # Matra → replace inherent 'a' with matra vowel
                    if next_ch in matras:
                        result.append(consonant_only + matras[next_ch])
                        i += 1
                        continue

                    # Anusvara after consonant
                    if next_ch == anusvara:
                        result.append(base + 'n')
                        i += 1
                        continue

                # Default: use full sound with inherent 'a'
                result.append(base)
                continue

            # Unknown Devanagari char — skip
            i += 1

        return ''.join(result)

    @staticmethod
    def _clean_text_for_speech(text: str) -> str:
        """
        Clean text before speaking:
        - Transliterate Hindi Devanagari to Romanized Hindi
        - Remove unwanted symbols (!#$^*_-=+|~`) in normal conversation
        - Keep them ONLY if it looks like math/code context
        - Replace common patterns with speakable versions
        """
        import re

        if not text:
            return text

        # STEP 0: Transliterate any Devanagari Hindi to Roman Hindi
        text = TTSEngine._transliterate_hindi(text)

        # Check if text is math/calculation context
        math_keywords = ['calculate', 'calc', 'math', 'equation', 'formula',
                         'hisaab', 'ganit', 'calculate karo', 'plus', 'minus',
                         'sum', 'multiply', 'divide', 'subtract', 'percentage',
                         'square root', 'power of']
        is_math = any(kw in text.lower() for kw in math_keywords)

        if not is_math:
            # Remove unwanted symbols from normal speech
            # Keep: letters, numbers, spaces, periods, commas, question marks, colons
            # Remove: ! # $ ^ * _ - = + | ~ ` @ % & \ { } [ ] < >
            text = re.sub(r'[!#$^*_=+|~`@%&\\{}\[\]<>]', ' ', text)
            text = re.sub(r'(?<!\d)-(?!\d)', ' ', text)  # Remove dash but keep negative numbers
            text = re.sub(r'\s+', ' ', text)  # Clean up multiple spaces

        # Replace common non-speakable patterns
        text = text.replace('...', ', ')
        text = text.replace('..', ', ')
        text = text.replace(' - ', ', ')
        text = text.replace('"', '')
        text = text.replace("'", '')

        return text.strip()

    # ── Language Detection ─────────────────────────────────────
    def _detect_language(self, text: str) -> str:
        """Detect if text contains Hindi script or is purely ASCII (English/Hinglish)."""
        import re
        # If the text contains any Devanagari characters, the en-IN voice might fail,
        # so we force the hi-IN voice which can read both Devanagari and English words.
        if re.search(r'[\u0900-\u097F]', text):
            return "hindi"
            
        ascii_count = sum(1 for c in text if ord(c) < 128)
        ratio = ascii_count / max(len(text), 1)
        # Fallback heuristic
        return "english" if ratio > 0.70 else "hindi"

    def _get_voice(self, lang: str = None) -> str:
        """Select voice based on language."""
        if lang and lang.lower() in ("hindi", "hi"):
            return self.voice_hindi
        return self.voice_english  # en-IN-PrabhatNeural handles Hinglish natively

    # ── Speak ──────────────────────────────────────────────────
    @handle_errors(user_message="Bol nahi pa raha, Boss.")
    async def speak(self, text: str, voice: str = None, wait: bool = True):
        """
        Speak text aloud: clean → synthesize → play.

        Args:
            text: Text to speak
            voice: Override voice (optional)
            wait: Wait for speech to complete
        """
        if not text or not text.strip():
            return

        if not _EDGE_TTS_AVAILABLE:
            logger.error("edge-tts not installed, printing instead")
            print(f"🔊 JARVIS: {text}")
            return

        # Clean text before speaking
        clean_text = self._clean_text_for_speech(text)
        if not clean_text:
            return

        # Auto-detect voice
        if not voice:
            lang = self._detect_language(clean_text)
            voice = self._get_voice(lang)

        logger.debug(f"TTS speaking ({voice}): {clean_text[:80]}...")

        try:
            # Generate audio
            filename = f"jarvis_tts_{uuid.uuid4().hex[:8]}.mp3"
            temp_path = self.temp_dir / filename
            communicate = edge_tts.Communicate(clean_text, voice, rate=self.rate)
            await communicate.save(str(temp_path))

            if not temp_path.exists() or temp_path.stat().st_size == 0:
                raise TTSError("TTS produced empty audio file")

            # Play audio
            if _PYGAME_AVAILABLE:
                await self._play_pygame(temp_path, wait)
            else:
                self._play_fallback(temp_path)
                print(f"🔊 JARVIS: {text}")

            # Cleanup temp file
            try:
                os.remove(temp_path)
            except OSError:
                pass

        except TTSError:
            raise
        except Exception as e:
            logger.error(f"TTS error: {e}")
            print(f"🔊 JARVIS: {text}")

    # ── Audio Playback ─────────────────────────────────────────
    async def _play_pygame(self, file_path: Path, wait: bool = True):
        """Play audio file using pygame."""
        try:
            self._speaking = True
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()

            if wait:
                while pygame.mixer.music.get_busy():
                    await asyncio.sleep(0.1)
        except Exception as e:
            logger.error(f"Audio playback error: {e}")
        finally:
            self._speaking = False

    def _play_fallback(self, file_path: Path):
        """Fallback: use Windows media player."""
        try:
            import subprocess
            subprocess.Popen(
                ["powershell", "-c",
                 f'(New-Object Media.SoundPlayer "{file_path}").PlaySync()'],
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except Exception as e:
            logger.error(f"Fallback playback failed: {e}")

    # ── Control ────────────────────────────────────────────────
    def stop(self):
        """Stop current speech."""
        if _PYGAME_AVAILABLE and self._speaking:
            pygame.mixer.music.stop()
            self._speaking = False
            logger.debug("TTS stopped")

    @property
    def is_speaking(self) -> bool:
        return self._speaking

    def cleanup_temp(self):
        """Remove leftover TTS temp files."""
        for f in self.temp_dir.glob("jarvis_tts_*.mp3"):
            try:
                os.remove(f)
            except OSError:
                pass

    async def list_voices(self, language: str = None) -> list:
        """List available Edge TTS voices."""
        if not _EDGE_TTS_AVAILABLE:
            return []
        voices = await edge_tts.list_voices()
        if language:
            voices = [v for v in voices if language.lower() in v["Locale"].lower()]
        return voices
