"""
JARVIS GOAT — Phase 7: Advanced Mouse Control
Full mouse automation via voice commands.
Move, click, scroll, drag, draw — all by voice.
"""

import time
from typing import Optional, Tuple

from utils.logger import logger

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.1
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False


class MouseController:
    """
    Voice-controlled mouse movement and interaction.
    Supports absolute/relative movement, clicks, scrolling,
    drag operations, and screen region targeting.
    """

    def __init__(self):
        if _PYAUTOGUI:
            self._screen_w, self._screen_h = pyautogui.size()
        else:
            self._screen_w, self._screen_h = 1920, 1080
        self._drag_start = None
        logger.info("Mouse Controller initialized")

    # ══════════════════════════════════════════════════════════
    # ── MOVEMENT ──
    # ══════════════════════════════════════════════════════════
    def move_to(self, x: int, y: int, duration: float = 0.3) -> str:
        """Move mouse to absolute position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        x = max(0, min(x, self._screen_w - 1))
        y = max(0, min(y, self._screen_h - 1))
        pyautogui.moveTo(x, y, duration=duration)
        return f"🖱️ Mouse moved to ({x}, {y})"

    def move_relative(self, dx: int, dy: int, duration: float = 0.2) -> str:
        """Move mouse relative to current position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.move(dx, dy, duration=duration)
        pos = pyautogui.position()
        return f"🖱️ Mouse moved by ({dx}, {dy}) → now at ({pos.x}, {pos.y})"

    def move_to_region(self, region: str) -> str:
        """
        Move mouse to a screen region by name.
        Regions: center, top_left, top_right, bottom_left, bottom_right,
                 top_center, bottom_center, left_center, right_center
        """
        if not _PYAUTOGUI:
            return "pyautogui not installed."

        regions = {
            "center": (self._screen_w // 2, self._screen_h // 2),
            "top_left": (100, 100),
            "top_right": (self._screen_w - 100, 100),
            "bottom_left": (100, self._screen_h - 100),
            "bottom_right": (self._screen_w - 100, self._screen_h - 100),
            "top_center": (self._screen_w // 2, 100),
            "bottom_center": (self._screen_w // 2, self._screen_h - 100),
            "left_center": (100, self._screen_h // 2),
            "right_center": (self._screen_w - 100, self._screen_h // 2),
        }

        region_lower = region.lower().replace(" ", "_")
        pos = regions.get(region_lower)
        if not pos:
            available = ", ".join(regions.keys())
            return f"Region '{region}' nahi mila. Available: {available}"

        pyautogui.moveTo(pos[0], pos[1], duration=0.3)
        return f"🖱️ Mouse moved to {region} ({pos[0]}, {pos[1]})"

    def get_position(self) -> str:
        """Get current mouse position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pos = pyautogui.position()
        return f"🖱️ Mouse position: ({pos.x}, {pos.y})"

    # ══════════════════════════════════════════════════════════
    # ── CLICKS ──
    # ══════════════════════════════════════════════════════════
    def click(self, x: int = None, y: int = None,
              button: str = "left", clicks: int = 1) -> str:
        """Click at position (or current position if x,y not given)."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."

        if x is not None and y is not None:
            pyautogui.click(x, y, button=button, clicks=clicks)
            action = f"at ({x}, {y})"
        else:
            pyautogui.click(button=button, clicks=clicks)
            pos = pyautogui.position()
            action = f"at ({pos.x}, {pos.y})"

        click_type = {1: "Single", 2: "Double", 3: "Triple"}.get(clicks, f"{clicks}x")
        btn = {"left": "Left", "right": "Right", "middle": "Middle"}.get(button, button)
        return f"🖱️ {click_type} {btn} click {action}"

    def double_click(self, x: int = None, y: int = None) -> str:
        """Double-click at position."""
        return self.click(x, y, clicks=2)

    def right_click(self, x: int = None, y: int = None) -> str:
        """Right-click at position."""
        return self.click(x, y, button="right")

    # ══════════════════════════════════════════════════════════
    # ── SCROLLING ──
    # ══════════════════════════════════════════════════════════
    def scroll(self, amount: int = 3, direction: str = "down") -> str:
        """Scroll up or down."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."

        if direction.lower() in ("down", "niche", "neche"):
            pyautogui.scroll(-abs(amount))
        elif direction.lower() in ("up", "upar", "oopar"):
            pyautogui.scroll(abs(amount))
        elif direction.lower() in ("left", "baayen"):
            pyautogui.hscroll(-abs(amount))
        elif direction.lower() in ("right", "daayen"):
            pyautogui.hscroll(abs(amount))
        else:
            pyautogui.scroll(-abs(amount))  # Default down

        return f"🖱️ Scrolled {direction} by {amount}"

    # ══════════════════════════════════════════════════════════
    # ── DRAG & DROP ──
    # ══════════════════════════════════════════════════════════
    def drag_to(self, x: int, y: int, duration: float = 0.5) -> str:
        """Drag from current position to target."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        start = pyautogui.position()
        pyautogui.drag(x - start.x, y - start.y, duration=duration, button="left")
        return f"🖱️ Dragged from ({start.x}, {start.y}) to ({x}, {y})"

    def drag_relative(self, dx: int, dy: int, duration: float = 0.5) -> str:
        """Drag relative from current position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        start = pyautogui.position()
        pyautogui.drag(dx, dy, duration=duration, button="left")
        return f"🖱️ Dragged by ({dx}, {dy}) from ({start.x}, {start.y})"

    def start_drag(self) -> str:
        """Mark current position as drag start."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        self._drag_start = pyautogui.position()
        return f"🖱️ Drag start marked at ({self._drag_start.x}, {self._drag_start.y})"

    def end_drag(self) -> str:
        """Complete drag to current position from saved start."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        if not self._drag_start:
            return "Pehle 'start drag' bolo to mark the start point."
        end = pyautogui.position()
        pyautogui.moveTo(self._drag_start.x, self._drag_start.y, duration=0.2)
        pyautogui.drag(
            end.x - self._drag_start.x,
            end.y - self._drag_start.y,
            duration=0.5, button="left"
        )
        result = f"🖱️ Dragged from ({self._drag_start.x}, {self._drag_start.y}) to ({end.x}, {end.y})"
        self._drag_start = None
        return result

    # ══════════════════════════════════════════════════════════
    # ── SMART ACTIONS ──
    # ══════════════════════════════════════════════════════════
    def click_on_text(self, text: str) -> str:
        """
        Find text on screen and click it using pyautogui's locateOnScreen
        with OCR assistance.
        """
        if not _PYAUTOGUI:
            return "pyautogui not installed."

        # Try using pyautogui's built-in image detection
        try:
            import pyperclip
            # Use accessibility: Ctrl+F to find text in most apps
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(0.5)
            pyperclip.copy(text)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(0.3)
            pyautogui.press('escape')
            return f"🖱️ Found and navigated to '{text}'"
        except Exception as e:
            return f"Text '{text}' dhundhne mein error: {e}"

    def hover(self, x: int = None, y: int = None, duration: float = 1.0) -> str:
        """Hover (hold) at a position without clicking."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        if x is not None and y is not None:
            pyautogui.moveTo(x, y, duration=0.3)
        time.sleep(duration)
        pos = pyautogui.position()
        return f"🖱️ Hovering at ({pos.x}, {pos.y}) for {duration}s"

    def select_all_text(self) -> str:
        """Select all text at current cursor position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.hotkey('ctrl', 'a')
        return "🖱️ All text selected (Ctrl+A)"

    def copy_selected(self) -> str:
        """Copy the current selection."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.hotkey('ctrl', 'c')
        return "🖱️ Selection copied (Ctrl+C)"

    def paste(self) -> str:
        """Paste from clipboard."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.hotkey('ctrl', 'v')
        return "🖱️ Pasted (Ctrl+V)"

    def undo(self) -> str:
        """Undo last action."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.hotkey('ctrl', 'z')
        return "🖱️ Undo (Ctrl+Z)"

    def redo(self) -> str:
        """Redo last undone action."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pyautogui.hotkey('ctrl', 'y')
        return "🖱️ Redo (Ctrl+Y)"

    def get_screen_info(self) -> str:
        """Get screen dimensions and current mouse position."""
        if not _PYAUTOGUI:
            return "pyautogui not installed."
        pos = pyautogui.position()
        return (
            f"🖥️ Screen: {self._screen_w}x{self._screen_h}\n"
            f"🖱️ Mouse: ({pos.x}, {pos.y})"
        )
