"""
JARVIS GOAT — Window Manager
Switch, snap, minimize, maximize windows using Win32 API and keyboard shortcuts.
"""

import time
from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


class WindowManager:
    """Manage windows with snap, switch, minimize/maximize all."""

    @staticmethod
    @handle_errors(user_message="Window switch karne mein problem, Boss.")
    async def switch_window() -> str:
        """Switch to next window (Alt+Tab)."""
        pyautogui.hotkey('alt', 'tab')
        return "Next window pe switch kar diya, Boss!"

    @staticmethod
    @handle_errors(user_message="Window snap karne mein problem, Boss.")
    async def snap_window(direction: str = "left") -> str:
        """Snap current window left or right."""
        direction = direction.lower().strip()
        if direction == "left":
            pyautogui.hotkey('win', 'left')
            return "Window left mein snap kar diya, Boss!"
        elif direction == "right":
            pyautogui.hotkey('win', 'right')
            return "Window right mein snap kar diya, Boss!"
        elif direction == "up" or direction == "maximize":
            pyautogui.hotkey('win', 'up')
            return "Window maximize kar diya, Boss!"
        elif direction == "down" or direction == "minimize":
            pyautogui.hotkey('win', 'down')
            return "Window minimize kar diya, Boss!"
        else:
            return f"'{direction}' samajh nahi aaya. left, right, up, down bol sakte ho."

    @staticmethod
    @handle_errors(user_message="Minimize karne mein problem, Boss.")
    async def minimize_all() -> str:
        """Minimize all windows (show desktop)."""
        pyautogui.hotkey('win', 'd')
        return "Sab windows minimize kar diye, Boss!"

    @staticmethod
    @handle_errors(user_message="Task view karne mein problem, Boss.")
    async def task_view() -> str:
        """Open task view to see all windows."""
        pyautogui.hotkey('win', 'tab')
        return "Task view khol diya, Boss!"

    @staticmethod
    @handle_errors(user_message="Window close karne mein problem, Boss.")
    async def close_current_window() -> str:
        """Close the current window."""
        pyautogui.hotkey('alt', 'f4')
        return "Current window band kar diya, Boss!"

    @staticmethod
    @handle_errors(user_message="New desktop karne mein problem, Boss.")
    async def new_virtual_desktop() -> str:
        """Create a new virtual desktop."""
        pyautogui.hotkey('win', 'ctrl', 'd')
        return "Naya virtual desktop bana diya, Boss!"

    @staticmethod
    @handle_errors(user_message="Desktop switch karne mein problem, Boss.")
    async def switch_desktop(direction: str = "next") -> str:
        """Switch between virtual desktops."""
        if direction in ("next", "right"):
            pyautogui.hotkey('win', 'ctrl', 'right')
            return "Next desktop pe switch kar diya, Boss!"
        elif direction in ("prev", "previous", "left"):
            pyautogui.hotkey('win', 'ctrl', 'left')
            return "Previous desktop pe switch kar diya, Boss!"
        return f"'{direction}' samajh nahi aaya."
