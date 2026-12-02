"""
JARVIS GOAT — Phase 6: Context-Aware Actions
Auto-save, auto-DND, smart app opener based on patterns.
"""

import asyncio
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List

from utils.logger import logger

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

DATA_DIR = Path(__file__).parent.parent / "data"
CONTEXT_FILE = DATA_DIR / "context_data.json"


class ContextActions:
    """
    Context-aware proactive actions system.
    Auto-save, auto-DND, smart app suggestions.
    """

    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._data = self._load_data()

        # State tracking
        self._face_visible = True
        self._face_gone_time = None
        self._dnd_active = False
        self._focus_session_active = False
        self._focus_start = None

        # Auto-save
        self._auto_save_enabled = True
        self._face_gone_threshold = 30  # seconds before auto-save triggers

        # App usage patterns
        self._app_log = []

        logger.info("Context-Aware Actions initialized")

    def _load_data(self) -> dict:
        if CONTEXT_FILE.exists():
            try:
                with open(CONTEXT_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "app_usage_patterns": {},  # hour -> {app: count}
            "focus_sessions": [],
            "auto_save_events": [],
            "dnd_history": [],
        }

    def _save_data(self):
        try:
            with open(CONTEXT_FILE, 'w') as f:
                json.dump(self._data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Context data save error: {e}")

    # ══════════════════════════════════════════════════════════
    # ── AUTO-SAVE WHEN OWNER WALKS AWAY ──
    # ══════════════════════════════════════════════════════════
    def update_face_status(self, face_visible: bool) -> Optional[str]:
        """
        Track face visibility. When face disappears for >30s, trigger auto-save.
        Called from the main loop's face detection cycle.
        """
        now = time.time()

        if face_visible:
            self._face_visible = True
            self._face_gone_time = None
            return None

        # Face just disappeared
        if self._face_visible and not face_visible:
            self._face_visible = False
            self._face_gone_time = now
            return None

        # Face still gone — check threshold
        if (not self._face_visible and self._face_gone_time and
                self._auto_save_enabled and
                (now - self._face_gone_time) >= self._face_gone_threshold):

            self._face_gone_time = None  # Reset to avoid repeated triggers
            return self._trigger_auto_save()

        return None

    def _trigger_auto_save(self) -> str:
        """Trigger Ctrl+S on the active window to auto-save work."""
        if not _PYAUTOGUI:
            return None

        try:
            pyautogui.hotkey('ctrl', 's')
            logger.info("Auto-save triggered (owner walked away)")

            today = datetime.now().strftime("%Y-%m-%d")
            self._data.setdefault("auto_save_events", []).append({
                "date": today,
                "time": datetime.now().strftime("%H:%M:%S"),
            })
            self._save_data()

            return "💾 Auto-save kiya! Boss chale gaye the toh kaam save kar diya."
        except Exception as e:
            logger.error(f"Auto-save error: {e}")
            return None

    def toggle_auto_save(self, enabled: bool = None) -> str:
        """Toggle auto-save feature."""
        if enabled is not None:
            self._auto_save_enabled = enabled
        else:
            self._auto_save_enabled = not self._auto_save_enabled

        status = "ON ✅" if self._auto_save_enabled else "OFF ❌"
        return f"💾 Auto-save: {status}"

    # ══════════════════════════════════════════════════════════
    # ── DO NOT DISTURB MODE ──
    # ══════════════════════════════════════════════════════════
    def enable_dnd(self, duration_min: int = 60, reason: str = "Focus") -> str:
        """Enable Do Not Disturb mode."""
        self._dnd_active = True
        self._dnd_end_time = time.time() + (duration_min * 60)
        self._dnd_reason = reason

        self._data.setdefault("dnd_history", []).append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "duration": duration_min,
            "reason": reason,
        })
        self._save_data()

        logger.info(f"DND enabled: {duration_min} min ({reason})")
        return (
            f"🔕 Do Not Disturb: ON\n"
            f"Duration: {duration_min} min\n"
            f"Reason: {reason}\n"
            f"Koi notification nahi aayegi ab."
        )

    def disable_dnd(self) -> str:
        """Disable Do Not Disturb mode."""
        self._dnd_active = False
        logger.info("DND disabled")
        return "🔔 Do Not Disturb: OFF — Notifications wapas on hain."

    def is_dnd(self) -> bool:
        """Check if DND is currently active."""
        if self._dnd_active and hasattr(self, '_dnd_end_time'):
            if time.time() >= self._dnd_end_time:
                self._dnd_active = False
                return False
        return self._dnd_active

    def get_dnd_status(self) -> str:
        """Get DND status."""
        if not self._dnd_active:
            return "🔔 DND is OFF"
        remaining = max(0, int((self._dnd_end_time - time.time()) / 60))
        return f"🔕 DND is ON — {remaining} min remaining ({self._dnd_reason})"

    # ══════════════════════════════════════════════════════════
    # ── FOCUS SESSION ──
    # ══════════════════════════════════════════════════════════
    def start_focus(self, duration_min: int = 25, task: str = "Work") -> str:
        """Start a focus/pomodoro session."""
        self._focus_session_active = True
        self._focus_start = time.time()
        self._focus_duration = duration_min
        self._focus_task = task

        # Also enable DND during focus
        self.enable_dnd(duration_min, f"Focus: {task}")

        return (
            f"🎯 Focus Session Started!\n"
            f"Task: {task}\n"
            f"Duration: {duration_min} min (Pomodoro)\n"
            f"DND auto-enabled. Full focus!"
        )

    def end_focus(self) -> str:
        """End the current focus session."""
        if not self._focus_session_active:
            return "Koi focus session active nahi hai."

        elapsed = int((time.time() - self._focus_start) / 60)
        self._focus_session_active = False

        self._data.setdefault("focus_sessions", []).append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "task": self._focus_task,
            "planned_min": self._focus_duration,
            "actual_min": elapsed,
        })
        self._save_data()
        self.disable_dnd()

        return (
            f"✅ Focus Session Complete!\n"
            f"Task: {self._focus_task}\n"
            f"Duration: {elapsed} min\n"
            f"Ab chhota break lo! 🧘"
        )

    def check_focus_timer(self) -> Optional[str]:
        """Check if focus session is complete. Called from main loop."""
        if (self._focus_session_active and self._focus_start and
                (time.time() - self._focus_start) >= (self._focus_duration * 60)):
            return self.end_focus()
        return None

    # ══════════════════════════════════════════════════════════
    # ── SMART APP SUGGESTIONS ──
    # ══════════════════════════════════════════════════════════
    def log_app_usage(self, app_name: str):
        """Log which app was opened at what hour."""
        hour = str(datetime.now().hour)
        patterns = self._data.setdefault("app_usage_patterns", {})
        hour_data = patterns.setdefault(hour, {})
        hour_data[app_name] = hour_data.get(app_name, 0) + 1
        # Save periodically (every 10 logs)
        self._app_log.append(app_name)
        if len(self._app_log) % 10 == 0:
            self._save_data()

    def suggest_apps(self) -> str:
        """Suggest apps based on current time and usage patterns."""
        hour = str(datetime.now().hour)
        patterns = self._data.get("app_usage_patterns", {})
        hour_data = patterns.get(hour, {})

        if not hour_data:
            return "Abhi tak koi usage pattern nahi hai. Use karte raho, main seekh lunga!"

        # Get top 3 apps for this hour
        sorted_apps = sorted(hour_data.items(), key=lambda x: -x[1])[:3]

        lines = [f"🕐 {hour}:00 ke aas paas aap usually ye use karte ho:"]
        for app, count in sorted_apps:
            lines.append(f"  📱 {app} ({count} times)")
        lines.append("\nKoi kholun?")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> dict:
        """Get context actions status."""
        return {
            "auto_save": self._auto_save_enabled,
            "dnd": self._dnd_active,
            "focus_active": self._focus_session_active,
            "focus_task": getattr(self, '_focus_task', None),
            "face_visible": self._face_visible,
        }

    def get_summary(self) -> str:
        """Get context actions summary."""
        status = self.get_status()
        lines = [
            "🧠 Context-Aware Status:",
            f"  💾 Auto-save: {'ON' if status['auto_save'] else 'OFF'}",
            f"  🔕 DND: {'ON' if status['dnd'] else 'OFF'}",
            f"  🎯 Focus: {'Active — ' + (status['focus_task'] or '') if status['focus_active'] else 'OFF'}",
            f"  👤 Face: {'Visible' if status['face_visible'] else 'Not visible'}",
        ]
        return "\n".join(lines)
