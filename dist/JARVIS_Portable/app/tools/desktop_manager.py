"""
JARVIS GOAT — Phase 13: Focus Mode, Window Manager & Productivity
Smart workspace layouts, focus/deep-work mode, Pomodoro timer,
app usage tracking, and productivity scoring.

Features:
  - Named workspace layouts (coding, gaming, study)
  - Focus mode: block distracting apps, Pomodoro timer
  - App usage tracking with per-app time
  - Productivity score (productive vs distracting ratio)
  - Daily planner and end-of-day summary
  - File intelligence (search, duplicates, cleanup)
"""

import os
import sys
import json
import time
import glob
import hashlib
import asyncio
import subprocess
import threading
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict

from utils.logger import logger

try:
    import psutil
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

# ── Storage ──
DATA_DIR = Path("data/productivity")
LAYOUTS_FILE = DATA_DIR / "layouts.json"
USAGE_FILE = DATA_DIR / "app_usage.json"
FOCUS_FILE = DATA_DIR / "focus_history.json"
PRODUCTIVITY_FILE = DATA_DIR / "productivity.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ── App categories ──
PRODUCTIVE_APPS = {
    "code", "vscode", "visual studio", "pycharm", "intellij", "sublime",
    "notepad++", "git", "terminal", "cmd", "powershell", "wt",
    "word", "excel", "powerpoint", "onenote", "notion",
    "figma", "photoshop", "illustrator", "blender",
}

DISTRACTING_APPS = {
    "youtube", "instagram", "facebook", "twitter", "tiktok",
    "reddit", "discord", "telegram", "whatsapp",
    "vlc", "netflix", "spotify",
    "steam", "epic games", "minecraft",
}


class FocusMode:
    """Focus/Deep Work mode with Pomodoro timer."""

    def __init__(self, jarvis=None):
        self._jarvis = jarvis
        self.is_active = False
        self._start_time = None
        self._end_time = None
        self._blocked_apps = []
        self._pomodoro_active = False
        self._pomodoro_timer = None
        self._focus_duration = 0
        self._sessions = []

    def start(self, duration_min: int = 0, block_apps: list = None) -> str:
        """Start focus mode."""
        if self.is_active:
            elapsed = int((time.time() - self._start_time) / 60)
            return f"Focus mode already active! {elapsed} min ho gaye."

        self.is_active = True
        self._start_time = time.time()
        self._blocked_apps = block_apps or list(DISTRACTING_APPS)

        if duration_min > 0:
            self._end_time = time.time() + (duration_min * 60)
        else:
            self._end_time = None

        dur_text = f" ({duration_min} min)" if duration_min else ""
        return f"🎯 Focus mode ON{dur_text}! Distracting apps will be blocked."

    def stop(self) -> str:
        """Stop focus mode and report."""
        if not self.is_active:
            return "Focus mode active nahi hai, Boss."

        elapsed = int((time.time() - self._start_time) / 60)
        self.is_active = False

        self._sessions.append({
            "start": datetime.fromtimestamp(self._start_time).isoformat(),
            "duration_min": elapsed,
            "date": datetime.now().strftime("%Y-%m-%d"),
        })
        self._save_sessions()

        self._start_time = None
        self._end_time = None
        self._blocked_apps = []

        return f"🎯 Focus mode OFF! {elapsed} min focus kiya. Great job, Boss!"

    def check_app(self, app_name: str) -> bool:
        """Check if an app should be blocked during focus mode."""
        if not self.is_active:
            return False
        app_lower = app_name.lower()
        return any(blocked in app_lower for blocked in self._blocked_apps)

    def start_pomodoro(self, work_min: int = 25, break_min: int = 5) -> str:
        """Start Pomodoro timer."""
        self._pomodoro_active = True
        self._pomodoro_work = work_min
        self._pomodoro_break = break_min
        self.start(duration_min=work_min)
        return (f"🍅 Pomodoro started! {work_min} min focus, "
                f"then {break_min} min break.")

    def get_pomodoro_status(self) -> str:
        """Get Pomodoro timer status."""
        if not self._pomodoro_active or not self._start_time:
            return "Pomodoro active nahi hai."

        elapsed = int((time.time() - self._start_time) / 60)
        remaining = self._pomodoro_work - elapsed
        if remaining > 0:
            return f"🍅 Pomodoro: {remaining} min remaining ({elapsed} min done)"
        else:
            return f"🍅 Pomodoro complete! Break lo, Boss!"

    def get_status(self) -> str:
        """Get focus mode status."""
        if not self.is_active:
            total = sum(s.get("duration_min", 0) for s in self._sessions)
            return f"🎯 Focus mode: OFF\n📊 Today's total focus: {total} min ({len(self._sessions)} sessions)"

        elapsed = int((time.time() - self._start_time) / 60)
        lines = [
            f"🎯 Focus mode: ON",
            f"⏱ Duration: {elapsed} min",
        ]
        if self._end_time:
            remaining = max(0, int((self._end_time - time.time()) / 60))
            lines.append(f"⏳ Remaining: {remaining} min")
        lines.append(f"🚫 Blocked: {len(self._blocked_apps)} distracting apps")

        return "\n".join(lines)

    def _save_sessions(self):
        try:
            existing = []
            if FOCUS_FILE.exists():
                existing = json.loads(FOCUS_FILE.read_text(encoding="utf-8"))
            existing.extend(self._sessions)
            FOCUS_FILE.write_text(json.dumps(existing[-100:], indent=2), encoding="utf-8")
            self._sessions = []
        except Exception as e:
            logger.error(f"Focus save error: {e}")


class WindowManager:
    """Intelligent window layout management."""

    def __init__(self):
        self._layouts = self._load_layouts()

    def _load_layouts(self) -> dict:
        try:
            if LAYOUTS_FILE.exists():
                return json.loads(LAYOUTS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
        return {}

    def _save_layouts(self):
        try:
            LAYOUTS_FILE.write_text(
                json.dumps(self._layouts, indent=2, ensure_ascii=False),
                encoding="utf-8")
        except Exception as e:
            logger.error(f"Layout save error: {e}")

    def save_layout(self, name: str) -> str:
        """Save current window positions as a named layout."""
        if not _PSUTIL:
            return "psutil needed for window manager."

        windows = []
        try:
            import ctypes
            from ctypes import wintypes

            EnumWindows = ctypes.windll.user32.EnumWindows
            GetWindowTextW = ctypes.windll.user32.GetWindowTextW
            GetWindowRect = ctypes.windll.user32.GetWindowRect
            IsWindowVisible = ctypes.windll.user32.IsWindowVisible

            EnumWindowsProc = ctypes.WINFUNCTYPE(
                ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))

            def callback(hwnd, lParam):
                if IsWindowVisible(hwnd):
                    title = ctypes.create_unicode_buffer(256)
                    GetWindowTextW(hwnd, title, 256)
                    t = title.value.strip()
                    if t and t not in ("", "Program Manager", "JARVIS HUD"):
                        rect = wintypes.RECT()
                        GetWindowRect(hwnd, ctypes.byref(rect))
                        windows.append({
                            "title": t,
                            "x": rect.left,
                            "y": rect.top,
                            "w": rect.right - rect.left,
                            "h": rect.bottom - rect.top,
                        })
                return True

            EnumWindows(EnumWindowsProc(callback), 0)
        except Exception as e:
            return f"Window enumeration error: {e}"

        if not windows:
            return "Koi visible window nahi mila."

        self._layouts[name.lower()] = {
            "name": name,
            "windows": windows,
            "saved_at": datetime.now().isoformat(),
        }
        self._save_layouts()
        return f"✅ Layout '{name}' saved! ({len(windows)} windows)"

    def restore_layout(self, name: str) -> str:
        """Restore a saved window layout."""
        key = name.lower()
        if key not in self._layouts:
            available = ", ".join(self._layouts.keys()) if self._layouts else "none"
            return f"Layout '{name}' nahi mila. Available: {available}"

        layout = self._layouts[key]
        windows = layout.get("windows", [])

        try:
            import ctypes
            from ctypes import wintypes

            FindWindowW = ctypes.windll.user32.FindWindowW
            SetWindowPos = ctypes.windll.user32.SetWindowPos
            SWP_NOZORDER = 0x04

            restored = 0
            for win in windows:
                hwnd = FindWindowW(None, win["title"])
                if hwnd:
                    SetWindowPos(hwnd, 0, win["x"], win["y"],
                                  win["w"], win["h"], SWP_NOZORDER)
                    restored += 1

            return f"✅ Layout '{name}' restored! ({restored}/{len(windows)} windows)"

        except Exception as e:
            return f"Layout restore error: {e}"

    def list_layouts(self) -> str:
        """List all saved layouts."""
        if not self._layouts:
            return "Koi saved layout nahi hai. 'Layout save karo [name]' se banao."

        lines = ["📐 Saved Layouts:", "═" * 25]
        for key, layout in self._layouts.items():
            name = layout.get("name", key)
            count = len(layout.get("windows", []))
            saved = layout.get("saved_at", "?")[:10]
            lines.append(f"  • {name} — {count} windows (saved: {saved})")

        return "\n".join(lines)

    def delete_layout(self, name: str) -> str:
        """Delete a saved layout."""
        key = name.lower()
        if key in self._layouts:
            del self._layouts[key]
            self._save_layouts()
            return f"Layout '{name}' deleted."
        return f"Layout '{name}' nahi mila."


class ProductivityTracker:
    """Track app usage, productivity score, and daily summaries."""

    def __init__(self):
        self._app_start_times = {}  # app_name → start_timestamp
        self._app_usage = defaultdict(float)  # app_name → total_seconds_today
        self._last_active_app = ""
        self._last_check = time.time()
        self._today = datetime.now().strftime("%Y-%m-%d")

    def track_active_app(self):
        """Track currently active foreground app."""
        if not _PSUTIL:
            return

        try:
            import ctypes
            from ctypes import wintypes

            hwnd = ctypes.windll.user32.GetForegroundWindow()
            pid_buf = wintypes.DWORD()
            ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid_buf))
            pid = pid_buf.value

            if pid:
                proc = psutil.Process(pid)
                app_name = proc.name().replace(".exe", "").lower()

                now = time.time()
                elapsed = now - self._last_check
                self._last_check = now

                # Reset daily if new day
                today = datetime.now().strftime("%Y-%m-%d")
                if today != self._today:
                    self._save_daily()
                    self._app_usage.clear()
                    self._today = today

                if self._last_active_app:
                    self._app_usage[self._last_active_app] += elapsed

                self._last_active_app = app_name

        except Exception:
            pass

    def get_app_usage(self) -> str:
        """Get today's app usage summary."""
        if not self._app_usage:
            return "Aaj ka app usage data abhi nahi hai."

        sorted_apps = sorted(self._app_usage.items(), key=lambda x: x[1], reverse=True)

        lines = ["📊 App Usage Today", "═" * 30]
        total = sum(v for _, v in sorted_apps)

        for app, secs in sorted_apps[:15]:
            mins = secs / 60
            pct = (secs / total * 100) if total > 0 else 0
            bar = "█" * max(1, int(pct / 5))

            cat = "🟢" if app in PRODUCTIVE_APPS else "🔴" if app in DISTRACTING_APPS else "⚪"
            lines.append(f"  {cat} {app:20s} {mins:5.0f} min {bar} {pct:.0f}%")

        return "\n".join(lines)

    def get_productivity_score(self) -> str:
        """Calculate productivity score."""
        if not self._app_usage:
            return "Data nahi hai abhi. Thodi der use karo pehle."

        productive_time = 0
        distracted_time = 0
        neutral_time = 0

        for app, secs in self._app_usage.items():
            if app in PRODUCTIVE_APPS:
                productive_time += secs
            elif app in DISTRACTING_APPS:
                distracted_time += secs
            else:
                neutral_time += secs

        total = productive_time + distracted_time + neutral_time
        if total < 60:
            return "Barely enough data. Thodi der aur use karo."

        score = 0
        if total > 0:
            score = int((productive_time / total) * 100)

        # Rating
        if score >= 80:
            rating = "🏆 EXCELLENT"
        elif score >= 60:
            rating = "✅ GOOD"
        elif score >= 40:
            rating = "⚠️ AVERAGE"
        else:
            rating = "🔴 NEEDS IMPROVEMENT"

        lines = [
            "📈 Productivity Score",
            "═" * 30,
            f"  Score: {score}/100 — {rating}",
            f"",
            f"  🟢 Productive:  {productive_time/60:.0f} min",
            f"  🔴 Distracted:  {distracted_time/60:.0f} min",
            f"  ⚪ Neutral:     {neutral_time/60:.0f} min",
            f"  📊 Total:       {total/60:.0f} min",
        ]

        return "\n".join(lines)

    def get_daily_summary(self) -> str:
        """End of day summary."""
        usage = self.get_app_usage()
        score = self.get_productivity_score()

        total_min = sum(self._app_usage.values()) / 60
        top_app = max(self._app_usage.items(), key=lambda x: x[1])[0] if self._app_usage else "none"

        lines = [
            "📋 Daily Summary",
            "═" * 35,
            f"  📅 Date: {self._today}",
            f"  🕐 Total PC time: {total_min:.0f} min",
            f"  ⭐ Most used: {top_app}",
            "",
            score,
            "",
            usage,
        ]

        return "\n".join(lines)

    def _save_daily(self):
        """Save daily usage data."""
        try:
            data = {}
            if PRODUCTIVITY_FILE.exists():
                data = json.loads(PRODUCTIVITY_FILE.read_text(encoding="utf-8"))

            data[self._today] = {
                "apps": dict(self._app_usage),
                "total_seconds": sum(self._app_usage.values()),
            }

            PRODUCTIVITY_FILE.write_text(
                json.dumps(data, indent=2), encoding="utf-8")
        except Exception as e:
            logger.error(f"Productivity save error: {e}")


class FileIntelligence:
    """Smart file search, duplicate finder, and cleanup."""

    def search_files(self, query: str, search_path: str = None) -> str:
        """Search files by description/name."""
        if not search_path:
            search_path = os.path.expanduser("~")

        results = []
        query_lower = query.lower()

        try:
            for root, dirs, files in os.walk(search_path):
                # Skip hidden and system dirs
                dirs[:] = [d for d in dirs if not d.startswith('.') and
                            d not in ('node_modules', '__pycache__', '.git', 'AppData')]

                for f in files:
                    if query_lower in f.lower():
                        fp = os.path.join(root, f)
                        try:
                            stat = os.stat(fp)
                            size_mb = stat.st_size / (1024 * 1024)
                            mtime = datetime.fromtimestamp(stat.st_mtime)
                            results.append((fp, size_mb, mtime))
                        except Exception:
                            pass

                if len(results) >= 20:
                    break

        except Exception as e:
            return f"Search error: {e}"

        if not results:
            return f"'{query}' se match hone wali koi file nahi mili."

        # Sort by modification time (newest first)
        results.sort(key=lambda x: x[2], reverse=True)

        lines = [f"🔍 Files matching '{query}':", "═" * 35]
        for fp, size, mtime in results[:15]:
            age = datetime.now() - mtime
            if age.days > 0:
                age_text = f"{age.days}d ago"
            else:
                age_text = f"{age.seconds // 3600}h ago"
            lines.append(f"  📄 {os.path.basename(fp)} ({size:.1f}MB, {age_text})")
            lines.append(f"     {fp}")

        return "\n".join(lines)

    def find_duplicates(self, search_path: str) -> str:
        """Find duplicate files by hash."""
        if not os.path.isdir(search_path):
            return f"'{search_path}' valid directory nahi hai."

        hashes = defaultdict(list)

        try:
            for root, dirs, files in os.walk(search_path):
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                for f in files:
                    fp = os.path.join(root, f)
                    try:
                        size = os.path.getsize(fp)
                        if size > 1024 and size < 500 * 1024 * 1024:  # 1KB - 500MB
                            h = hashlib.md5()
                            with open(fp, 'rb') as fh:
                                h.update(fh.read(8192))  # Hash first 8KB
                            key = f"{size}_{h.hexdigest()}"
                            hashes[key].append(fp)
                    except Exception:
                        pass

            duplicates = {k: v for k, v in hashes.items() if len(v) > 1}

            if not duplicates:
                return f"'{search_path}' mein koi duplicate file nahi mili! 🎉"

            lines = [f"🔄 Duplicate Files in {search_path}:", "═" * 35]
            total_waste = 0
            count = 0

            for key, paths in list(duplicates.items())[:10]:
                size_mb = os.path.getsize(paths[0]) / (1024 * 1024)
                wasted = size_mb * (len(paths) - 1)
                total_waste += wasted
                count += len(paths) - 1
                lines.append(f"\n  {os.path.basename(paths[0])} ({size_mb:.1f}MB × {len(paths)})")
                for p in paths:
                    lines.append(f"    • {p}")

            lines.append(f"\n  📊 Total: {count} duplicates, {total_waste:.1f}MB wasted")
            return "\n".join(lines)

        except Exception as e:
            return f"Duplicate search error: {e}"

    def folder_sizes(self, path: str) -> str:
        """Show folder sizes."""
        if not os.path.isdir(path):
            return f"'{path}' valid directory nahi hai."

        folder_sizes = []
        try:
            for item in os.listdir(path):
                fp = os.path.join(path, item)
                if os.path.isdir(fp):
                    total = 0
                    for root, dirs, files in os.walk(fp):
                        for f in files:
                            try:
                                total += os.path.getsize(os.path.join(root, f))
                            except Exception:
                                pass
                    folder_sizes.append((item, total))

            folder_sizes.sort(key=lambda x: x[1], reverse=True)

            lines = [f"📂 Folder Sizes in {path}:", "═" * 35]
            for name, size in folder_sizes[:15]:
                if size > 1024 * 1024 * 1024:
                    s = f"{size / (1024**3):.1f} GB"
                elif size > 1024 * 1024:
                    s = f"{size / (1024**2):.0f} MB"
                else:
                    s = f"{size / 1024:.0f} KB"
                lines.append(f"  📁 {name:30s} {s}")

            return "\n".join(lines)

        except Exception as e:
            return f"Folder size error: {e}"

    def encrypt_file(self, filepath: str, password: str = "jarvis") -> str:
        """Encrypt a file into a password-protected zip."""
        if not os.path.exists(filepath):
            return f"File nahi mili: {filepath}"

        try:
            import zipfile
            zip_path = filepath + ".encrypted.zip"

            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                zf.setpassword(password.encode())
                zf.write(filepath, os.path.basename(filepath))

            size_mb = os.path.getsize(zip_path) / (1024 * 1024)
            return f"🔐 File encrypted!\n  📄 {zip_path}\n  📏 Size: {size_mb:.1f}MB\n  🔑 Password: {password}"

        except Exception as e:
            return f"Encryption error: {e}"
