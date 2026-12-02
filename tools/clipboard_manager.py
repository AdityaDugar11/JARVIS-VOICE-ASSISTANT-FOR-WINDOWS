"""
JARVIS GOAT — Phase 6: Clipboard History Manager
Tracks clipboard history and allows pasting previous items.
"""

import asyncio
import threading
import time
from datetime import datetime
from typing import List, Optional

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyperclip
    _PYPERCLIP = True
except ImportError:
    _PYPERCLIP = False

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


class ClipboardHistory:
    """Track and manage clipboard history."""

    def __init__(self, max_items: int = 50):
        self._history: List[dict] = []
        self._max_items = max_items
        self._monitoring = False
        self._last_content = ""
        self._monitor_thread = None

    def start_monitoring(self):
        """Start monitoring clipboard in background."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info("Clipboard monitoring started")

    def stop_monitoring(self):
        """Stop clipboard monitoring."""
        self._monitoring = False
        logger.info("Clipboard monitoring stopped")

    def _monitor_loop(self):
        """Background loop to track clipboard changes."""
        while self._monitoring:
            try:
                if _PYPERCLIP:
                    current = pyperclip.paste()
                else:
                    import subprocess
                    result = subprocess.run(
                        ["powershell", "-Command", "Get-Clipboard"],
                        capture_output=True, text=True, timeout=2,
                        creationflags=0x08000000,
                    )
                    current = result.stdout.strip() if result.returncode == 0 else ""

                if current and current != self._last_content:
                    self._last_content = current
                    self._history.insert(0, {
                        "content": current[:500],  # Truncate long content
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "full_length": len(current),
                    })
                    # Trim history
                    if len(self._history) > self._max_items:
                        self._history = self._history[:self._max_items]
                    logger.debug(f"Clipboard: new item ({len(current)} chars)")

            except Exception:
                pass

            time.sleep(1)  # Check every second

    @handle_errors(user_message="Clipboard history mein problem, Boss.")
    async def get_history(self, count: int = 10) -> str:
        """Get recent clipboard history."""
        if not self._history:
            return "Clipboard history khaali hai, Boss. Kuch copy karo pehle."

        items = self._history[:count]
        lines = []
        for i, item in enumerate(items, 1):
            content = item["content"]
            if len(content) > 80:
                content = content[:80] + "..."
            lines.append(f"{i}. [{item['time']}] {content}")

        return f"Clipboard history ({len(items)} items):\n" + "\n".join(lines)

    @handle_errors(user_message="Clipboard paste karne mein problem, Boss.")
    async def paste_item(self, index: int = 0) -> str:
        """Paste a specific item from clipboard history."""
        if not self._history:
            return "History khaali hai, Boss."
        if index < 0 or index >= len(self._history):
            return f"Item {index + 1} nahi mila, Boss."

        content = self._history[index]["content"]

        if _PYPERCLIP:
            pyperclip.copy(content)
        else:
            import subprocess
            subprocess.run(
                ["powershell", "-Command", f"Set-Clipboard -Value '{content}'"],
                capture_output=True, timeout=2, creationflags=0x08000000,
            )

        if _PYAUTOGUI:
            pyautogui.hotkey("ctrl", "v")

        return f"Item {index + 1} paste kar diya, Boss!"

    @handle_errors(user_message="Clipboard clear karne mein problem, Boss.")
    async def clear_history(self) -> str:
        """Clear clipboard history."""
        self._history.clear()
        return "Clipboard history clear kar diya, Boss."

    @handle_errors(user_message="Clipboard search mein problem, Boss.")
    async def search_history(self, query: str) -> str:
        """Search clipboard history."""
        matches = [
            item for item in self._history
            if query.lower() in item["content"].lower()
        ]
        if not matches:
            return f"'{query}' clipboard history mein nahi mila, Boss."

        lines = []
        for i, item in enumerate(matches[:5], 1):
            content = item["content"][:80]
            lines.append(f"{i}. [{item['time']}] {content}")

        return f"Found {len(matches)} matches:\n" + "\n".join(lines)
