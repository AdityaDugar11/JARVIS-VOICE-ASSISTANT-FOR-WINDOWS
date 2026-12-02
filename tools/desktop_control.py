"""
JARVIS GOAT — Desktop & System Control Tools
Window management, app launching, system controls, keyboard/mouse.
"""

import asyncio
import os
import subprocess
import shutil
from typing import Optional

from utils.logger import logger
from utils.error_handler import ToolExecutionError, handle_errors

try:
    import psutil
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    from pynput.keyboard import Key, Controller as KBController
    from pynput.mouse import Controller as MouseController
    _PYNPUT = True
except ImportError:
    _PYNPUT = False


# ── App Name → Start Menu Search Name Mapping ───────────────────
APP_MAP = {
    "notepad": "notepad",
    "calculator": "calculator",
    "calc": "calculator",
    "paint": "paint",
    "cmd": "cmd",
    "terminal": "terminal",
    "powershell": "powershell",
    "explorer": "file explorer",
    "file explorer": "file explorer",
    "task manager": "task manager",
    "settings": "settings",
    "control panel": "control panel",
    "chrome": "chrome",
    "google chrome": "google chrome",
    "edge": "microsoft edge",
    "microsoft edge": "microsoft edge",
    "firefox": "firefox",
    "brave": "brave",
    "vscode": "visual studio code",
    "vs code": "visual studio code",
    "visual studio code": "visual studio code",
    "word": "word",
    "excel": "excel",
    "powerpoint": "powerpoint",
    "outlook": "outlook",
    "spotify": "spotify",
    "discord": "discord",
    "telegram": "telegram",
    "whatsapp": "whatsapp",
    "vlc": "vlc",
    "snipping tool": "snipping tool",
}


class DesktopControl:
    """Desktop and system control tools for JARVIS."""

    # ── Application Management ───────────────────────────────────

    @staticmethod
    @handle_errors(user_message="App kholne mein problem aayi, Boss.")
    async def open_application(app_name: str) -> str:
        """
        Open an application using Windows Start menu search.
        Press Win key → type app name → Enter.
        This works for any installed app regardless of PATH.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import time

        app_lower = app_name.lower().strip()
        # Use the mapped name if available, otherwise use what user said
        search_name = APP_MAP.get(app_lower, app_name).replace(".exe", "")

        logger.info(f"Opening app via Start menu: '{search_name}'")

        # Press Windows key to open Start menu
        pyautogui.press('win')
        time.sleep(1)  # Wait for Start menu to open

        # Type the app name
        pyautogui.typewrite(search_name, interval=0.05)
        time.sleep(0.8)  # Wait for search results to appear

        # Press Enter to launch the top result
        pyautogui.press('enter')

        logger.info(f"Launched '{app_name}' via Start menu search")
        return f"{app_name} khol diya, Boss!"

    @staticmethod
    @handle_errors(user_message="Chrome tabs kholne mein problem aayi, Boss.")
    async def open_chrome_tabs(count: int = 1, urls: list = None) -> str:
        """
        Open multiple new tabs in Chrome.
        If URLs provided, opens each URL in a new tab.
        Otherwise opens N blank new tabs.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import time

        # Ensure Chrome is open first
        try:
            windows = pyautogui.getWindowsWithTitle("Chrome")
            if not windows:
                windows = [w for w in pyautogui.getAllWindows()
                           if "chrome" in w.title.lower() or "google" in w.title.lower()]
        except Exception:
            windows = []

        if not windows:
            # Open Chrome first
            pyautogui.press('win')
            time.sleep(1)
            pyautogui.typewrite('chrome', interval=0.05)
            time.sleep(0.8)
            pyautogui.press('enter')
            time.sleep(2)
        else:
            # Focus Chrome
            try:
                win = windows[0]
                if win.isMinimized:
                    win.restore()
                    time.sleep(0.3)
                win.activate()
                time.sleep(0.5)
            except Exception:
                pass

        if urls:
            # Open each URL in a new tab
            for i, url in enumerate(urls):
                pyautogui.hotkey('ctrl', 't')
                time.sleep(0.5)
                try:
                    import pyperclip
                    pyperclip.copy(url.strip())
                    pyautogui.hotkey('ctrl', 'v')
                except ImportError:
                    pyautogui.typewrite(url.strip(), interval=0.02)
                time.sleep(0.3)
                pyautogui.press('enter')
                time.sleep(0.5)
            return f"Chrome mein {len(urls)} tabs khol diye URLs ke saath, Boss!"
        else:
            # Open N blank tabs
            count = max(1, min(count, 20))  # Cap at 20
            for i in range(count):
                pyautogui.hotkey('ctrl', 't')
                time.sleep(0.3)
            return f"Chrome mein {count} new tabs khol diye, Boss!"

    @staticmethod
    @handle_errors(user_message="App band karne mein problem aayi, Boss.")
    async def close_application(app_name: str) -> str:
        """
        Close an application by finding its window and pressing Alt+F4.
        Does NOT open the app — only finds existing windows.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import time

        app_lower = app_name.lower().strip()
        search_name = APP_MAP.get(app_lower, app_name)

        logger.info(f"Closing app: '{app_name}' (search: '{search_name}')")

        # Method 1: Find window by title using pyautogui
        try:
            windows = pyautogui.getWindowsWithTitle(search_name)
            if not windows:
                # Try partial match
                all_windows = pyautogui.getAllWindows()
                windows = [w for w in all_windows
                           if search_name.lower() in w.title.lower() and w.title.strip()]

            if windows:
                win = windows[0]
                try:
                    win.activate()
                    time.sleep(0.5)
                except Exception:
                    try:
                        win.minimize()
                        time.sleep(0.3)
                        win.restore()
                        time.sleep(0.5)
                    except Exception:
                        pass

                pyautogui.hotkey('alt', 'F4')
                time.sleep(0.5)
                logger.info(f"Closed '{app_name}' via Alt+F4")
                return f"{app_name} band kar diya, Boss!"

        except Exception as e:
            logger.warning(f"Window search failed: {e}")

        # Method 2: Kill process by name using psutil
        if _PSUTIL:
            killed = False
            for proc in psutil.process_iter(['name']):
                try:
                    pname = proc.info['name'] or ""
                    if search_name.lower() in pname.lower():
                        proc.terminate()
                        killed = True
                        logger.info(f"Terminated process: {pname}")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            if killed:
                return f"{app_name} band kar diya, Boss!"

        # Method 3: Use taskkill command
        try:
            proc_names = {
                "chrome": "chrome.exe", "edge": "msedge.exe",
                "microsoft edge": "msedge.exe", "firefox": "firefox.exe",
                "notepad": "notepad.exe", "word": "WINWORD.EXE",
                "excel": "EXCEL.EXE", "vscode": "Code.exe",
                "vs code": "Code.exe", "visual studio code": "Code.exe",
                "spotify": "Spotify.exe", "discord": "Discord.exe",
                "telegram": "Telegram.exe", "vlc": "vlc.exe",
            }
            exe_name = proc_names.get(app_lower) or proc_names.get(search_name.lower())
            if exe_name:
                subprocess.run(
                    ['taskkill', '/IM', exe_name, '/F'],
                    capture_output=True, creationflags=0x08000000
                )
                return f"{app_name} band kar diya, Boss!"
        except Exception:
            pass

        return f"'{app_name}' ka window nahi mila, Boss. Lagta hai ye khula nahi hai."

    @staticmethod
    @handle_errors(user_message="App focus karne mein problem aayi, Boss.")
    async def focus_application(app_name: str) -> str:
        """
        Bring an already-open application window to the front.
        Does NOT open the app — only focuses existing window.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import time

        app_lower = app_name.lower().strip()
        search_name = APP_MAP.get(app_lower, app_name)

        logger.info(f"Focusing app: '{app_name}' (search: '{search_name}')")

        try:
            # Search for matching windows
            windows = pyautogui.getWindowsWithTitle(search_name)
            if not windows:
                all_windows = pyautogui.getAllWindows()
                windows = [w for w in all_windows
                           if search_name.lower() in w.title.lower() and w.title.strip()]

            if windows:
                win = windows[0]
                try:
                    # If minimized, restore first
                    if win.isMinimized:
                        win.restore()
                        time.sleep(0.3)
                    win.activate()
                    time.sleep(0.3)
                    logger.info(f"Focused '{app_name}' — window: '{win.title}'")
                    return f"{app_name} front mein le aaya, Boss!"
                except Exception:
                    # Fallback: minimize then restore to bring to front
                    try:
                        win.minimize()
                        time.sleep(0.2)
                        win.restore()
                        time.sleep(0.3)
                        logger.info(f"Focused '{app_name}' via restore")
                        return f"{app_name} front mein le aaya, Boss!"
                    except Exception as e:
                        logger.warning(f"Focus fallback failed: {e}")

            return f"'{app_name}' ka window nahi mila, Boss. Lagta hai ye khula nahi hai."

        except Exception as e:
            logger.error(f"Focus error: {e}")
            return f"{app_name} focus karne mein problem aayi."

    # ── System Controls ──────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Volume set karne mein problem, Boss.")
    async def set_volume(level) -> str:
        """
        Set system volume. Accepts:
        - int 0-100: exact volume level
        - "up": increase volume
        - "down": decrease volume
        - "mute": toggle mute
        """
        import subprocess
        import time as _time

        level_str = str(level).lower().strip()

        # ── Mute toggle ──
        if level_str in ("mute", "unmute"):
            if _PYAUTOGUI:
                pyautogui.press('volumemute')
                return "Mute toggle kar diya, Boss!"
            elif _PYNPUT:
                from pynput.keyboard import Key, Controller
                kb = Controller()
                kb.press(Key.media_volume_mute)
                kb.release(Key.media_volume_mute)
                return "Mute toggle kar diya, Boss!"
            return "Volume control available nahi hai."

        # ── Volume Up ──
        if level_str == "up":
            if _PYAUTOGUI:
                for _ in range(5):
                    pyautogui.press('volumeup')
                    _time.sleep(0.05)
                return "Volume badha diya, Boss!"
            elif _PYNPUT:
                from pynput.keyboard import Key, Controller
                kb = Controller()
                for _ in range(5):
                    kb.press(Key.media_volume_up)
                    kb.release(Key.media_volume_up)
                    _time.sleep(0.05)
                return "Volume badha diya, Boss!"
            return "Volume control available nahi hai."

        # ── Volume Down ──
        if level_str == "down":
            if _PYAUTOGUI:
                for _ in range(5):
                    pyautogui.press('volumedown')
                    _time.sleep(0.05)
                return "Volume kam kar diya, Boss!"
            elif _PYNPUT:
                from pynput.keyboard import Key, Controller
                kb = Controller()
                for _ in range(5):
                    kb.press(Key.media_volume_down)
                    kb.release(Key.media_volume_down)
                    _time.sleep(0.05)
                return "Volume kam kar diya, Boss!"
            return "Volume control available nahi hai."

        # ── Numeric level (0-100) ──
        try:
            level = int(level)
        except (ValueError, TypeError):
            return f"Volume level samajh nahi aaya: {level}"

        level = max(0, min(100, level))

        # Method 1: PowerShell with nircmd (most reliable on Windows)
        try:
            nircmd_level = int(level / 100 * 65535)
            result = subprocess.run(
                ['nircmd', 'setsysvolume', str(nircmd_level)],
                capture_output=True, creationflags=0x08000000
            )
            if result.returncode == 0:
                logger.info(f"Volume set to {level}% via nircmd")
                return f"Volume {level}% kar diya, Boss!"
        except FileNotFoundError:
            pass

        # Method 2: PowerShell with Windows audio
        try:
            ps_cmd = (
                f'$wshShell = New-Object -ComObject WScript.Shell; '
                f'1..50 | ForEach-Object {{ $wshShell.SendKeys([char]174) }}; '  # 50x volume down = 0
                f'Start-Sleep -Milliseconds 100; '
                f'1..{level // 2} | ForEach-Object {{ $wshShell.SendKeys([char]175) }}'  # volume up
            )
            result = subprocess.run(
                ['powershell', '-Command', ps_cmd],
                capture_output=True, creationflags=0x08000000,
                timeout=10
            )
            if result.returncode == 0:
                logger.info(f"Volume set to {level}% via PowerShell")
                return f"Volume {level}% kar diya, Boss!"
        except Exception as e:
            logger.warning(f"PowerShell volume failed: {e}")

        # Method 3: pyautogui media keys
        if _PYAUTOGUI:
            # Reset to 0 first, then press up proportionally
            for _ in range(50):
                pyautogui.press('volumedown')
            _time.sleep(0.2)
            presses = level // 2  # Each press is ~2%
            for _ in range(presses):
                pyautogui.press('volumeup')
                _time.sleep(0.02)
            logger.info(f"Volume set to ~{level}% via media keys")
            return f"Volume {level}% kar diya, Boss!"

        return "Volume control available nahi hai. nircmd install karo for exact control."

    # ── Brightness Control ──────────────────────────────────────
    @staticmethod
    @handle_errors(user_message="Brightness set karne mein problem, Boss.")
    async def set_brightness(level: int) -> str:
        """Set screen brightness (0-100) using PowerShell WMI."""
        level = max(0, min(100, int(level)))
        try:
            import subprocess
            ps_cmd = (
                f'(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods)'
                f'.WmiSetBrightness(1, {level})'
            )
            result = subprocess.run(
                ['powershell', '-Command', ps_cmd],
                capture_output=True, text=True, creationflags=0x08000000
            )
            if result.returncode == 0:
                logger.info(f"Brightness set to {level}%")
                return f"Brightness {level}% kar diya, Boss!"
            else:
                return "Brightness control laptop ke liye hai, Boss. Desktop pe ye kaam nahi karta."
        except Exception as e:
            return f"Brightness set nahi ho paya: {e}"

    # ── Scroll Control ──────────────────────────────────────────
    _scroll_task = None  # Background scrolling task
    _scrolling = False

    @staticmethod
    @handle_errors(user_message="Scroll karne mein problem, Boss.")
    async def scroll(direction: str = "down", amount: int = 10) -> str:
        """Scroll up or down. Default amount is 10 (big scroll)."""
        if not _PYAUTOGUI:
            return "pyautogui install karo."

        direction = direction.lower().strip()
        # Windows scroll delta is typically 120 per notch. We multiply by 120 so 'amount' means notches.
        clicks = (amount * 120) if direction == "up" else -(amount * 120)
        pyautogui.scroll(clicks)
        logger.info(f"Scrolled {direction} by {amount}")
        return f"{direction.capitalize()} scroll kar diya, Boss!"

    @classmethod
    async def start_auto_scroll(cls, direction: str = "down", speed: float = 0.3) -> str:
        """Start continuous auto-scrolling in background."""
        if not _PYAUTOGUI:
            return "pyautogui install karo."

        if cls._scrolling:
            return "Scrolling already chal rahi hai, Boss! Stop bolna pehle."

        cls._scrolling = True
        # Multiply by 120 for Windows wheel notches
        clicks = -120 if direction.lower() == "down" else 120  

        async def _scroll_loop():
            while cls._scrolling:
                pyautogui.scroll(clicks)
                await asyncio.sleep(speed)

        import asyncio
        cls._scroll_task = asyncio.create_task(_scroll_loop())
        logger.info(f"Auto-scrolling started: {direction}")
        return f"Auto scrolling shuru kar di {direction} direction mein, Boss! Stop bolna jab rukna ho."

    @classmethod
    async def stop_auto_scroll(cls) -> str:
        """Stop continuous auto-scrolling."""
        cls._scrolling = False
        if cls._scroll_task:
            cls._scroll_task.cancel()
            try:
                await cls._scroll_task
            except Exception:
                pass
            cls._scroll_task = None
        logger.info("Auto-scrolling stopped")
        return "Scrolling band kar di, Boss!"

    @staticmethod
    @handle_errors(user_message="System control mein problem, Boss.")
    async def system_control(action: str) -> str:
        """Perform system control action."""
        action = action.lower().strip()

        if action == "shutdown":
            logger.info("System shutdown requested")
            os.system("shutdown /s /t 5")
            return "5 second mein PC shutdown ho jayega, Boss!"

        elif action == "restart":
            logger.info("System restart requested")
            os.system("shutdown /r /t 5")
            return "5 second mein PC restart ho jayega, Boss!"

        elif action == "lock":
            logger.info("System lock requested")
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return "PC lock kar diya, Boss!"

        elif action == "sleep":
            logger.info("System sleep requested")
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return "PC sleep mode mein ja raha hai, Boss!"

        else:
            return f"'{action}' samajh nahi aaya. shutdown, restart, lock, ya sleep bol sakte ho."

    # ── Keyboard Shortcuts ───────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Keyboard shortcut mein problem, Boss.")
    async def keyboard_shortcut(keys: str) -> str:
        """Execute a keyboard shortcut like 'ctrl+c', 'alt+tab', 'win+d'."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        keys_lower = keys.lower().strip()
        parts = [k.strip() for k in keys_lower.replace("+", " ").split()]

        # Map common names
        key_map = {
            "ctrl": "ctrl", "control": "ctrl",
            "alt": "alt",
            "shift": "shift",
            "win": "win", "windows": "win",
            "tab": "tab", "enter": "enter", "return": "enter",
            "esc": "escape", "escape": "escape",
            "space": "space",
            "delete": "delete", "del": "delete",
            "backspace": "backspace",
            "up": "up", "down": "down", "left": "left", "right": "right",
            "f1": "f1", "f2": "f2", "f3": "f3", "f4": "f4",
            "f5": "f5", "f6": "f6", "f7": "f7", "f8": "f8",
            "f9": "f9", "f10": "f10", "f11": "f11", "f12": "f12",
        }

        mapped = [key_map.get(k, k) for k in parts]
        logger.info(f"Executing shortcut: {' + '.join(mapped)}")
        pyautogui.hotkey(*mapped)
        return f"Shortcut {keys} press kar diya, Boss!"

    # ── Type Text ────────────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Text type karne mein problem, Boss.")
    async def type_text(text: str, interval: float = 0.02) -> str:
        """Type text at current cursor position (does NOT open any app)."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import pyperclip
        logger.info(f"Typing text: {text[:50]}...")

        # Use clipboard for non-ASCII (Hinglish, Hindi, etc)
        if not text.isascii():
            pyperclip.copy(text)
            pyautogui.hotkey('ctrl', 'v')
        else:
            pyautogui.typewrite(text, interval=interval)
        return "Text type kar diya, Boss!"

    @staticmethod
    @handle_errors(user_message="Notepad mein type karne mein problem, Boss.")
    async def type_in_notepad(text: str) -> str:
        """Open Notepad and type text in it."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        import time
        import pyperclip

        logger.info(f"Opening Notepad and typing: {text[:50]}...")

        # Open Notepad via Start menu
        pyautogui.press('win')
        time.sleep(1)
        pyautogui.typewrite('notepad', interval=0.05)
        time.sleep(0.8)
        pyautogui.press('enter')
        time.sleep(1.5)  # Wait for Notepad to open

        # Type the text
        if not text.isascii():
            pyperclip.copy(text)
            pyautogui.hotkey('ctrl', 'v')
        else:
            pyautogui.typewrite(text, interval=0.02)

        return "Notepad mein type kar diya, Boss!"

    # ── System Status ────────────────────────────────────────────

    @staticmethod
    def get_system_status() -> dict:
        """Get current system status."""
        if not _PSUTIL:
            return {"error": "psutil not installed"}

        try:
            battery = psutil.sensors_battery()
        except Exception:
            battery = None

        return {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "memory_used_gb": round(psutil.virtual_memory().used / (1024**3), 1),
            "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 1),
            "disk_percent": psutil.disk_usage("C:\\").percent,
            "battery_percent": battery.percent if battery else None,
            "battery_plugged": battery.power_plugged if battery else None,
        }

    @staticmethod
    def format_system_status(lang: str = "hinglish") -> str:
        """Get formatted system status string."""
        status = DesktopControl.get_system_status()

        if "error" in status:
            return "System information available nahi hai."

        if lang == "hinglish":
            parts = [
                f"CPU {status['cpu_percent']}% use ho raha hai",
                f"Memory {status['memory_percent']}% ({status['memory_used_gb']}/{status['memory_total_gb']} GB)",
                f"Disk {status['disk_percent']}% bhara hai",
            ]
            if status["battery_percent"] is not None:
                charging = "charging" if status["battery_plugged"] else "battery pe"
                parts.append(f"Battery {status['battery_percent']}% ({charging})")
            return "System status: " + ", ".join(parts)
        else:
            parts = [
                f"CPU: {status['cpu_percent']}%",
                f"RAM: {status['memory_percent']}%",
                f"Disk: {status['disk_percent']}%",
            ]
            if status["battery_percent"] is not None:
                parts.append(f"Battery: {status['battery_percent']}%")
            return "System Status: " + " | ".join(parts)

    # ── Screenshot ───────────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Screenshot lene mein problem, Boss.")
    async def take_screenshot(save_path: str = None) -> str:
        """Take a screenshot, save it, and open it."""
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        if save_path is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            save_dir = os.path.join(
                os.path.expanduser("~"), "Desktop", "JARVIS GOAT", "screenshots"
            )
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, f"screenshot_{timestamp}.png")

        screenshot = pyautogui.screenshot()
        screenshot.save(save_path)
        logger.info(f"Screenshot saved: {save_path}")

        # Auto-open the screenshot
        try:
            os.startfile(save_path)
            logger.info(f"Screenshot opened: {save_path}")
        except Exception as e:
            logger.warning(f"Could not open screenshot: {e}")

        return f"Screenshot le liya aur open kar diya: {save_path}"

    # ── File Operations ──────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="File operation mein problem, Boss.")
    async def file_operation(action: str, path: str, content: str = None) -> str:
        """Perform file operations."""
        action = action.lower().strip()

        if action == "create":
            os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content or "")
            logger.info(f"File created: {path}")
            return f"File bana diya: {path}"

        elif action == "delete":
            if os.path.isfile(path):
                os.remove(path)
                logger.info(f"File deleted: {path}")
                return f"File delete kar diya: {path}"
            elif os.path.isdir(path):
                shutil.rmtree(path)
                logger.info(f"Folder deleted: {path}")
                return f"Folder delete kar diya: {path}"
            else:
                return f"Ye path exist nahi karta: {path}"

        elif action == "rename":
            if content and os.path.exists(path):
                new_path = os.path.join(os.path.dirname(path), content)
                os.rename(path, new_path)
                logger.info(f"Renamed: {path} → {new_path}")
                return f"Rename kar diya: {content}"
            return "Rename ke liye naya naam chahiye."

        elif action == "read":
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read(5000)  # Read first 5000 chars
                return text
            return f"File nahi mili: {path}"

        elif action == "search":
            results = []
            search_dir = os.path.dirname(path) or "."
            search_name = os.path.basename(path).lower()
            for root, dirs, files in os.walk(search_dir):
                for f in files:
                    if search_name in f.lower():
                        results.append(os.path.join(root, f))
                        if len(results) >= 20:
                            break
                if len(results) >= 20:
                    break
            if results:
                return "Ye files mili:\n" + "\n".join(results[:10])
            return "Koi file nahi mili is naam se."

        elif action == "open":
            if os.path.exists(path):
                os.startfile(path)
                logger.info(f"File opened: {path}")
                return f"File khol di: {path}"
            return f"File nahi mili: {path}"

        return f"Unknown action: {action}"

    # ── Google Search ────────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Search karne mein problem, Boss.")
    async def search_google(query: str) -> str:
        """Open Google search in default browser."""
        import webbrowser
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        logger.info(f"Google search: {query}")
        return f"Google pe '{query}' search kar diya, Boss!"

    # ── Play Media ───────────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Media play karne mein problem, Boss.")
    async def play_media(query: str, platform: str = "youtube") -> str:
        """Play media on YouTube or other platform."""
        import webbrowser

        if platform.lower() == "youtube":
            try:
                import urllib.request
                import re
                search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
                html = urllib.request.urlopen(search_url)
                video_ids = re.findall(r"watch\?v=(\S{11})", html.read().decode())
                if video_ids:
                    url = f"https://www.youtube.com/watch?v={video_ids[0]}"
                    webbrowser.open(url)
                    logger.info(f"YouTube playing: {query}")
                    return f"YouTube pe '{query}' play kar diya, Boss!"
            except Exception as e:
                logger.warning(f"YouTube autoplay failed: {e}")
            # Fallback to search
            url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(url)
            logger.info(f"YouTube search: {query}")
            return f"YouTube pe '{query}' khol diya, Boss!"
        elif platform.lower() == "spotify":
            url = f"https://open.spotify.com/search/{query.replace(' ', '%20')}"
            webbrowser.open(url)
            return f"Spotify pe '{query}' khol diya, Boss!"
        else:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}+{platform}"
            webbrowser.open(url)
            return f"'{query}' search kar diya {platform} pe, Boss!"

    # ── Weather ──────────────────────────────────────────────────

    @staticmethod
    @handle_errors(user_message="Weather info lene mein problem, Boss.")
    async def get_weather(city: str, api_key: str = None) -> str:
        """Get weather information."""
        if not api_key:
            import webbrowser
            webbrowser.open(f"https://www.google.com/search?q=weather+{city}")
            return f"Google pe {city} ka weather khol diya, Boss! API key set karo for direct info."

        try:
            import requests
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            resp = requests.get(url, timeout=10)
            data = resp.json()

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]
            return f"{city} mein abhi {temp}°C hai, {desc}, humidity {humidity}%."
        except Exception as e:
            return f"Weather data mil nahi raha: {e}"
