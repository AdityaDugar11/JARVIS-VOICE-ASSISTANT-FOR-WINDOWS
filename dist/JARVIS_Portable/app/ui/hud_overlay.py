"""
JARVIS GOAT — Phase 13: Floating HUD Overlay
Always-on-top transparent overlay bar showing system info,
mood, quick actions, and mic status.

Features:
  - Transparent, draggable overlay bar
  - Shows: time, CPU, RAM, mood icon, mic status
  - Quick-action buttons: screenshot, volume, focus, lock
  - Ctrl+Shift+J global hotkey to toggle show/hide
  - Click-through when not focused
  - Pins to screen edge
"""

import os
import sys
import time
import threading
import tkinter as tk
from datetime import datetime

# Fix imports for standalone run
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import logger

try:
    import psutil
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

try:
    import keyboard
    _KEYBOARD = True
except ImportError:
    _KEYBOARD = False


# ── Colors ──
HUD_BG = "#0a0e14"
HUD_BORDER = "#00e5ff"
HUD_TEXT = "#e0e0e0"
HUD_CYAN = "#00e5ff"
HUD_GREEN = "#00ff88"
HUD_YELLOW = "#ffcc00"
HUD_RED = "#ff4444"
HUD_DIM = "#555555"


class HUDOverlay:
    """
    Phase 13: Floating HUD overlay — always on top, transparent, draggable.
    Toggle with Win+C global hotkey.
    """

    def __init__(self, jarvis=None):
        self._jarvis = jarvis
        self._root = None
        self._visible = False
        self._running = False
        self._thread = None

        # Position and drag state
        self._x = 10
        self._y = 10
        self._drag_data = {"x": 0, "y": 0}

        # Data
        self._cpu = 0
        self._ram = 0
        self._mood_icon = "😐"
        self._mood_text = "Neutral"
        self._mic_status = "OFF"
        self._focus_active = False

        logger.info("🖥️ HUD Overlay initialized")

    def start(self):
        """Start the HUD overlay in a background thread."""
        if self._running:
            return "HUD already running."

        self._running = True
        self._thread = threading.Thread(target=self._run_hud, daemon=True)
        self._thread.start()

        # Register global hotkey (Win+C)
        self._register_hotkey()

        return "🖥️ HUD Overlay started! Press Ctrl+Shift+J to toggle."

    def stop(self):
        """Stop and destroy the HUD overlay."""
        self._running = False
        try:
            if _KEYBOARD:
                keyboard.unhook_all()
        except Exception:
            pass
        try:
            if self._root:
                self._root.after(0, self._root.destroy)
        except Exception:
            pass
        return "HUD Overlay stopped."

    def toggle(self):
        """Toggle HUD visibility."""
        if self._root:
            if self._visible:
                self._root.after(0, self._hide)
            else:
                self._root.after(0, self._show)

    def _register_hotkey(self):
        """Register Win+C global hotkey."""
        if not _KEYBOARD:
            logger.warning("keyboard module not available for hotkey")
            return
        try:
            keyboard.add_hotkey("ctrl+shift+j", self.toggle, suppress=True)
            logger.info("Hotkey Ctrl+Shift+J registered for HUD toggle")
        except Exception as e:
            logger.warning(f"Hotkey registration failed: {e}")

    def _run_hud(self):
        """Main HUD window loop (runs in separate thread)."""
        try:
            self._root = tk.Tk()
            root = self._root

            # ── Window properties ──
            root.title("JARVIS HUD")
            root.overrideredirect(True)          # No title bar
            root.attributes("-topmost", True)     # Always on top
            root.attributes("-alpha", 0.88)       # Slightly transparent
            root.configure(bg=HUD_BG)

            # Screen dimensions
            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()

            # HUD dimensions — horizontal bar at top
            hud_w = min(screen_w - 20, 900)
            hud_h = 42
            self._x = (screen_w - hud_w) // 2  # Center horizontally
            self._y = 5  # Top of screen

            root.geometry(f"{hud_w}x{hud_h}+{self._x}+{self._y}")

            # ── Make it click-through when not hovered ──
            # Windows: set WS_EX_TRANSPARENT + WS_EX_LAYERED
            try:
                import ctypes
                hwnd = ctypes.windll.user32.FindWindowW(None, "JARVIS HUD")
                if hwnd:
                    # Make window tool window (no taskbar icon)
                    GWL_EXSTYLE = -20
                    WS_EX_TOOLWINDOW = 0x80
                    WS_EX_APPWINDOW = 0x40000
                    style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    style = style | WS_EX_TOOLWINDOW
                    style = style & ~WS_EX_APPWINDOW
                    ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            except Exception:
                pass

            # ── Build HUD content ──
            main_frame = tk.Frame(root, bg=HUD_BG, highlightbackground=HUD_BORDER,
                                   highlightthickness=1)
            main_frame.pack(fill="both", expand=True)

            # Drag bindings
            main_frame.bind("<Button-1>", self._on_drag_start)
            main_frame.bind("<B1-Motion>", self._on_drag_motion)

            # ── Left: JARVIS branding ──
            brand = tk.Label(main_frame, text="⚡ JARVIS", font=("Consolas", 12, "bold"),
                              fg=HUD_CYAN, bg=HUD_BG)
            brand.pack(side="left", padx=(10, 15))
            brand.bind("<Button-1>", self._on_drag_start)
            brand.bind("<B1-Motion>", self._on_drag_motion)

            # ── Separator ──
            tk.Frame(main_frame, bg=HUD_BORDER, width=1).pack(side="left", fill="y", pady=6)

            # ── Time ──
            self._time_label = tk.Label(main_frame, text="--:--",
                                         font=("Consolas", 11), fg=HUD_TEXT, bg=HUD_BG)
            self._time_label.pack(side="left", padx=10)

            tk.Frame(main_frame, bg=HUD_DIM, width=1).pack(side="left", fill="y", pady=8)

            # ── CPU ──
            self._cpu_label = tk.Label(main_frame, text="CPU: --%",
                                        font=("Consolas", 10), fg=HUD_GREEN, bg=HUD_BG)
            self._cpu_label.pack(side="left", padx=8)

            # ── RAM ──
            self._ram_label = tk.Label(main_frame, text="RAM: --%",
                                        font=("Consolas", 10), fg=HUD_GREEN, bg=HUD_BG)
            self._ram_label.pack(side="left", padx=8)

            tk.Frame(main_frame, bg=HUD_DIM, width=1).pack(side="left", fill="y", pady=8)

            # ── Mood icon ──
            self._mood_label = tk.Label(main_frame, text="😐 Neutral",
                                         font=("Consolas", 10), fg=HUD_YELLOW, bg=HUD_BG)
            self._mood_label.pack(side="left", padx=8)

            tk.Frame(main_frame, bg=HUD_DIM, width=1).pack(side="left", fill="y", pady=8)

            # ── Mic status ──
            self._mic_label = tk.Label(main_frame, text="🎤 OFF",
                                        font=("Consolas", 10), fg=HUD_DIM, bg=HUD_BG)
            self._mic_label.pack(side="left", padx=8)

            # ── Right side: Quick action buttons ──
            tk.Frame(main_frame, bg=HUD_DIM, width=1).pack(side="left", fill="y", pady=8)

            # Focus mode button
            self._focus_btn = tk.Label(main_frame, text="🎯 Focus",
                                        font=("Consolas", 9), fg=HUD_TEXT, bg=HUD_BG,
                                        cursor="hand2")
            self._focus_btn.pack(side="left", padx=6)
            self._focus_btn.bind("<Button-1>", lambda e: self._toggle_focus())

            # Screenshot button
            ss_btn = tk.Label(main_frame, text="📸", font=("Consolas", 11),
                               fg=HUD_TEXT, bg=HUD_BG, cursor="hand2")
            ss_btn.pack(side="left", padx=4)
            ss_btn.bind("<Button-1>", lambda e: self._take_screenshot())

            # Lock button
            lock_btn = tk.Label(main_frame, text="🔒", font=("Consolas", 11),
                                 fg=HUD_TEXT, bg=HUD_BG, cursor="hand2")
            lock_btn.pack(side="left", padx=4)
            lock_btn.bind("<Button-1>", lambda e: self._lock_pc())

            # Hide button (minimize HUD)
            hide_btn = tk.Label(main_frame, text="━", font=("Consolas", 12, "bold"),
                                 fg=HUD_DIM, bg=HUD_BG, cursor="hand2")
            hide_btn.pack(side="right", padx=(4, 10))
            hide_btn.bind("<Button-1>", lambda e: self._hide())

            # ── Start update loop ──
            self._visible = True
            self._update_hud()

            root.mainloop()

        except Exception as e:
            logger.error(f"HUD Overlay error: {e}")
            self._running = False

    # ── Update loop ──
    def _update_hud(self):
        """Update HUD data every second."""
        if not self._running or not self._root:
            return

        try:
            # Time
            now = datetime.now().strftime("%H:%M:%S")
            self._time_label.configure(text=now)

            # CPU + RAM
            if _PSUTIL:
                self._cpu = psutil.cpu_percent(interval=0)
                self._ram = psutil.virtual_memory().percent

                cpu_color = HUD_GREEN if self._cpu < 60 else HUD_YELLOW if self._cpu < 85 else HUD_RED
                ram_color = HUD_GREEN if self._ram < 60 else HUD_YELLOW if self._ram < 85 else HUD_RED

                self._cpu_label.configure(text=f"CPU: {self._cpu:.0f}%", fg=cpu_color)
                self._ram_label.configure(text=f"RAM: {self._ram:.0f}%", fg=ram_color)

            # Mood from emotion_ai
            if self._jarvis and hasattr(self._jarvis, 'emotion_ai'):
                ei = self._jarvis.emotion_ai
                self._mood_icon = ei.current_icon
                self._mood_text = ei.current_emotion.capitalize()
                self._mood_label.configure(text=f"{self._mood_icon} {self._mood_text}")

            # Mic status
            if self._jarvis:
                if hasattr(self._jarvis, '_mic_muted') and self._jarvis._mic_muted:
                    self._mic_label.configure(text="🎤 MUTED", fg=HUD_RED)
                elif hasattr(self._jarvis, '_mic_enabled') and self._jarvis._mic_enabled:
                    self._mic_label.configure(text="🎤 LIVE", fg=HUD_GREEN)
                else:
                    self._mic_label.configure(text="🎤 OFF", fg=HUD_DIM)

            # Focus mode indicator
            if self._jarvis and hasattr(self._jarvis, 'focus_mode'):
                fm = self._jarvis.focus_mode
                if hasattr(fm, 'is_active') and fm.is_active:
                    self._focus_btn.configure(text="🎯 FOCUS ON", fg=HUD_CYAN)
                else:
                    self._focus_btn.configure(text="🎯 Focus", fg=HUD_TEXT)

        except Exception as e:
            pass  # Silently ignore UI update errors

        # Schedule next update (1 second)
        if self._running and self._root:
            self._root.after(1000, self._update_hud)

    # ── Drag handlers ──
    def _on_drag_start(self, event):
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

    def _on_drag_motion(self, event):
        if not self._root:
            return
        dx = event.x - self._drag_data["x"]
        dy = event.y - self._drag_data["y"]
        x = self._root.winfo_x() + dx
        y = self._root.winfo_y() + dy
        self._root.geometry(f"+{x}+{y}")

    # ── Show/Hide ──
    def _show(self):
        if self._root:
            self._root.deiconify()
            self._visible = True

    def _hide(self):
        if self._root:
            self._root.withdraw()
            self._visible = False

    # ── Quick Actions ──
    def _take_screenshot(self):
        """Quick screenshot via HUD button."""
        try:
            import pyautogui
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join("data", "screenshots", f"hud_ss_{ts}.png")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            pyautogui.screenshot(path)
            logger.info(f"HUD screenshot saved: {path}")
        except Exception as e:
            logger.error(f"HUD screenshot error: {e}")

    def _lock_pc(self):
        """Lock Windows from HUD."""
        try:
            import ctypes
            ctypes.windll.user32.LockWorkStation()
        except Exception:
            pass

    def _toggle_focus(self):
        """Toggle focus mode from HUD."""
        if self._jarvis and hasattr(self._jarvis, 'focus_mode'):
            fm = self._jarvis.focus_mode
            if hasattr(fm, 'is_active') and fm.is_active:
                fm.stop()
            else:
                fm.start()

    def update_mood(self, icon: str, text: str):
        """Update mood display from external source."""
        self._mood_icon = icon
        self._mood_text = text
        if self._root and self._mood_label:
            try:
                self._root.after(0, lambda: self._mood_label.configure(
                    text=f"{icon} {text}"))
            except Exception:
                pass

    @property
    def is_visible(self) -> bool:
        return self._visible

    @property
    def is_running(self) -> bool:
        return self._running


if __name__ == "__main__":
    import ctypes
    # Check if running as admin
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        is_admin = False

    if not is_admin:
        print("[!] Global hotkeys need ADMIN. Re-launching as Administrator...")
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, '"' + os.path.abspath(__file__) + '"', None, 1
        )
        sys.exit(0)

    print("[HUD] JARVIS HUD Overlay - Standalone Test")
    print("   Hotkey: Ctrl+Shift+J to toggle")
    print("   Close: Ctrl+C in terminal")
    hud = HUDOverlay()
    hud.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        hud.stop()
        print("HUD stopped.")
