"""
JARVIS GOAT — Configuration Management
All defaults work out-of-the-box with zero configuration.
Optional .env file overrides via os.environ.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

# Load .env file if it exists
_ENV_PATH = Path(__file__).parent / ".env"
if _ENV_PATH.exists():
    with open(_ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)


@dataclass
class Config:
    """Central configuration for JARVIS GOAT."""

    # ── Project Paths ──────────────────────────────────────────
    base_dir: Path = field(default_factory=lambda: Path(__file__).parent)

    @property
    def data_dir(self) -> Path:
        p = self.base_dir / "data"
        p.mkdir(exist_ok=True)
        return p

    @property
    def logs_dir(self) -> Path:
        p = self.base_dir / "logs"
        p.mkdir(exist_ok=True)
        return p

    @property
    def temp_dir(self) -> Path:
        p = self.base_dir / "temp"
        p.mkdir(exist_ok=True)
        return p

    # ── Ollama (Local LLM) ─────────────────────────────────────
    ollama_model: str = field(
        default_factory=lambda: _env("OLLAMA_MODEL", "gemma4:31b-cloud")
    )
    ollama_host: str = field(
        default_factory=lambda: _env("OLLAMA_HOST", "http://localhost:11434")
    )
    ollama_timeout: int = 600  # seconds (10 min for large code gen)

    # ── User ───────────────────────────────────────────────────
    user_name: str = field(
        default_factory=lambda: _env("USER_NAME", "Boss")
    )
    language: str = field(
        default_factory=lambda: _env("LANGUAGE", "hinglish")
    )  # hinglish | hindi | english

    # ── Voice — TTS ────────────────────────────────────────────
    tts_voice_hindi: str = field(
        default_factory=lambda: _env("TTS_VOICE_HINDI", "en-IN-PrabhatNeural")
    )
    tts_voice_english: str = field(
        default_factory=lambda: _env("TTS_VOICE_ENGLISH", "en-IN-PrabhatNeural")
    )
    tts_rate: str = "+0%"   # speech speed adjustment

    # ── Voice — STT ────────────────────────────────────────────
    stt_language: str = field(
        default_factory=lambda: _env("STT_LANGUAGE", "en-US")
    )
    stt_timeout: int = 5        # seconds to wait for speech
    stt_phrase_limit: int = 15  # max seconds per phrase

    # ── Wake Word ──────────────────────────────────────────────
    wake_word: str = field(
        default_factory=lambda: _env("WAKE_WORD", "jarvis")
    )

    # ── Memory ─────────────────────────────────────────────────
    db_path: Path = field(default=None)
    conversation_window: int = 20  # messages to send to LLM

    # ── Security ───────────────────────────────────────────────
    confirm_destructive: bool = True
    confirmation_timeout: int = 10  # seconds

    # ── Telegram (Phase 6, optional) ───────────────────────────
    telegram_token: str = field(
        default_factory=lambda: _env("TELEGRAM_TOKEN", "")
    )
    telegram_admin_id: str = field(
        default_factory=lambda: _env("TELEGRAM_ADMIN_ID", "")
    )

    def __post_init__(self):
        if self.db_path is None:
            self.db_path = self.data_dir / "jarvis.db"

        # Fix Ollama host — system OLLAMA_HOST env may not have protocol
        if self.ollama_host and not self.ollama_host.startswith(("http://", "https://")):
            self.ollama_host = f"http://{self.ollama_host}"
        # Replace 0.0.0.0 with localhost (0.0.0.0 is for binding, not connecting)
        if self.ollama_host:
            self.ollama_host = self.ollama_host.replace("0.0.0.0", "localhost")

    # ── Helpers ────────────────────────────────────────────────
    def get_tts_voice(self, lang: str = None) -> str:
        """Return the TTS voice name based on language."""
        lang = lang or self.language
        if lang in ("hindi", "hinglish", "hi"):
            return self.tts_voice_hindi
        return self.tts_voice_english

    def validate(self) -> list[str]:
        """Validate configuration. Returns list of warnings."""
        warnings = []
        if not self.ollama_host:
            warnings.append("Ollama host not set — LLM will not work")
        if not self.ollama_model:
            warnings.append("Ollama model not set — defaulting to gemma4:31b-cloud")
        if self.telegram_token == "":
            warnings.append("Telegram token not set — remote control disabled")
        return warnings
