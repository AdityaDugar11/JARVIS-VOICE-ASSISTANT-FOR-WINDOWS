"""
JARVIS GOAT — Structured Logging System
Colored console output, rotating file logs, separate error & action logs.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


# ── ANSI Colors ────────────────────────────────────────────────
class _Colors:
    RESET = "\033[0m"
    GREY = "\033[38;5;245m"
    BLUE = "\033[38;5;75m"
    GREEN = "\033[38;5;114m"
    YELLOW = "\033[38;5;221m"
    RED = "\033[38;5;203m"
    BOLD_RED = "\033[1;38;5;196m"
    CYAN = "\033[38;5;80m"


_LEVEL_COLORS = {
    logging.DEBUG: _Colors.GREY,
    logging.INFO: _Colors.GREEN,
    logging.WARNING: _Colors.YELLOW,
    logging.ERROR: _Colors.RED,
    logging.CRITICAL: _Colors.BOLD_RED,
}


class _ColorFormatter(logging.Formatter):
    """Adds ANSI color codes to console log output."""

    FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    DATE_FMT = "%H:%M:%S"

    def format(self, record: logging.LogRecord) -> str:
        color = _LEVEL_COLORS.get(record.levelno, _Colors.RESET)
        fmt = f"{color}{self.FORMAT}{_Colors.RESET}"
        formatter = logging.Formatter(fmt, datefmt=self.DATE_FMT)
        return formatter.format(record)


class _FileFormatter(logging.Formatter):
    """Clean formatter for log files."""

    FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(filename)s:%(lineno)d | %(message)s"
    DATE_FMT = "%Y-%m-%d %H:%M:%S"

    def format(self, record: logging.LogRecord) -> str:
        formatter = logging.Formatter(self.FORMAT, datefmt=self.DATE_FMT)
        return formatter.format(record)


def setup_logger(
    name: str = "JARVIS",
    logs_dir: Path = None,
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
) -> logging.Logger:
    """
    Create and configure the JARVIS logger.

    Returns a logger with:
    - Colored console handler
    - Rotating file handler (jarvis.log)
    - Error-only file handler (errors.log)
    """
    if logs_dir is None:
        logs_dir = Path(__file__).parent.parent / "logs"
    logs_dir.mkdir(exist_ok=True)

    logger = logging.getLogger(name)

    # Avoid duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # ── Console Handler ────────────────────────────────────
    console = logging.StreamHandler(sys.stdout)
    console.setLevel(console_level)
    console.setFormatter(_ColorFormatter())
    logger.addHandler(console)

    # ── Main File Handler (rotating) ───────────────────────
    main_file = RotatingFileHandler(
        logs_dir / "jarvis.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    main_file.setLevel(file_level)
    main_file.setFormatter(_FileFormatter())
    logger.addHandler(main_file)

    # ── Error File Handler ─────────────────────────────────
    error_file = RotatingFileHandler(
        logs_dir / "errors.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    error_file.setLevel(logging.ERROR)
    error_file.setFormatter(_FileFormatter())
    logger.addHandler(error_file)

    # ── Action / Security Log ──────────────────────────────
    action_file = RotatingFileHandler(
        logs_dir / "actions.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    action_file.setLevel(logging.INFO)
    action_file.setFormatter(_FileFormatter())
    action_logger = logging.getLogger(f"{name}.actions")
    action_logger.addHandler(action_file)
    action_logger.setLevel(logging.INFO)

    return logger


# Convenience: module-level logger
logger = setup_logger()
action_logger = logging.getLogger("JARVIS.actions")
