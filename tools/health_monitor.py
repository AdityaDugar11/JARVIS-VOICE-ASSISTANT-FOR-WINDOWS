"""
JARVIS GOAT — Phase 6: Health Monitor
Posture detection, eye strain alerts, water reminders,
exercise suggestions, and break tracking.
"""

import asyncio
import json
import time
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from utils.logger import logger

# ── MediaPipe for pose estimation ──
try:
    import mediapipe as mp
    import cv2
    # Verify that solutions is available (not always present)
    _test = mp.solutions.pose
    _MEDIAPIPE = True
except (ImportError, AttributeError):
    _MEDIAPIPE = False

DATA_DIR = Path(__file__).parent.parent / "data"
HEALTH_FILE = DATA_DIR / "health_data.json"


class HealthMonitor:
    """
    Proactive health monitoring system.
    Tracks posture, eye strain, water intake, and exercise breaks.
    """

    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._data = self._load_data()

        # Timers
        self._last_water_reminder = time.time()
        self._last_break_reminder = time.time()
        self._last_eye_reminder = time.time()
        self._last_posture_check = time.time()
        self._session_start = time.time()

        # Config (in minutes)
        self._water_interval = 30       # Remind every 30 min
        self._break_interval = 45       # Break every 45 min
        self._eye_interval = 20         # 20-20-20 rule: every 20 min
        self._posture_interval = 15     # Check posture every 15 min

        # Posture detection
        self._pose = None
        if _MEDIAPIPE:
            try:
                self._pose = mp.solutions.pose.Pose(
                    static_image_mode=False,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5,
                )
            except Exception as e:
                logger.warning(f"Pose init failed (protobuf mismatch?): {e}")
                self._pose = None

        # State
        self._monitoring = False
        self._bad_posture_count = 0
        self._water_count = 0
        self._break_count = 0

        logger.info("Health Monitor initialized")

    def _load_data(self) -> dict:
        """Load health data from JSON."""
        if HEALTH_FILE.exists():
            try:
                with open(HEALTH_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "daily_water": {},
            "daily_breaks": {},
            "daily_exercises": {},
            "posture_alerts": {},
            "eye_strain_alerts": {},
            "settings": {
                "water_interval_min": 30,
                "break_interval_min": 45,
                "eye_interval_min": 20,
                "posture_interval_min": 15,
            },
        }

    def _save_data(self):
        """Save health data to JSON."""
        try:
            with open(HEALTH_FILE, 'w') as f:
                json.dump(self._data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Health data save error: {e}")

    def _today(self) -> str:
        return datetime.now().strftime("%Y-%m-%d")

    # ══════════════════════════════════════════════════════════
    # ── POSTURE DETECTION ──
    # ══════════════════════════════════════════════════════════
    def check_posture(self, frame) -> Optional[str]:
        """
        Analyze posture from a webcam frame using MediaPipe Pose.
        Returns a warning string if bad posture detected, None otherwise.
        """
        if not self._pose or frame is None:
            return None

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self._pose.process(rgb)

            if not results.pose_landmarks:
                return None

            landmarks = results.pose_landmarks.landmark

            # Key landmarks
            nose = landmarks[mp.solutions.pose.PoseLandmark.NOSE]
            left_shoulder = landmarks[mp.solutions.pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_SHOULDER]
            left_ear = landmarks[mp.solutions.pose.PoseLandmark.LEFT_EAR]
            right_ear = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_EAR]

            # Calculate shoulder midpoint
            shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
            ear_mid_y = (left_ear.y + right_ear.y) / 2

            # Check if head is too far forward (neck strain)
            # When slouching, the nose/ear drops relative to shoulders
            head_drop = nose.y - shoulder_mid_y
            shoulder_tilt = abs(left_shoulder.y - right_shoulder.y)

            warnings = []

            # Head too far forward/down (slouching)
            if head_drop < -0.15:
                warnings.append("Boss, bahut jhuk ke baith rahe ho! Seedha baitho 🪑")
                self._bad_posture_count += 1

            # Shoulders uneven (leaning to one side)
            if shoulder_tilt > 0.05:
                warnings.append("Ek taraf jhuk rahe ho Boss, balance karo!")
                self._bad_posture_count += 1

            if warnings:
                today = self._today()
                self._data.setdefault("posture_alerts", {})\
                    .setdefault(today, []).append({
                        "time": datetime.now().strftime("%H:%M"),
                        "type": "bad_posture",
                    })
                self._save_data()
                return " | ".join(warnings)

        except Exception as e:
            logger.debug(f"Posture check error: {e}")

        return None

    # ══════════════════════════════════════════════════════════
    # ── PROACTIVE REMINDERS ──
    # ══════════════════════════════════════════════════════════
    def get_pending_reminders(self) -> list:
        """
        Check all timers and return any pending health reminders.
        Called periodically from the main loop.
        """
        now = time.time()
        reminders = []

        # Water reminder
        if (now - self._last_water_reminder) >= (self._water_interval * 60):
            reminders.append({
                "type": "water",
                "message": f"💧 Paani pi lo Boss! Last {self._water_interval} min se nahi piye.",
                "priority": "medium",
            })
            self._last_water_reminder = now

        # Eye strain (20-20-20 rule)
        if (now - self._last_eye_reminder) >= (self._eye_interval * 60):
            reminders.append({
                "type": "eye_strain",
                "message": "👁️ 20-20-20 Rule: 20 feet door dekho, 20 seconds ke liye. Aankho ko rest do!",
                "priority": "medium",
            })
            self._last_eye_reminder = now
            today = self._today()
            self._data.setdefault("eye_strain_alerts", {})\
                .setdefault(today, []).append(datetime.now().strftime("%H:%M"))
            self._save_data()

        # Break reminder
        if (now - self._last_break_reminder) >= (self._break_interval * 60):
            session_min = int((now - self._session_start) / 60)
            exercises = self._get_exercise_suggestion()
            reminders.append({
                "type": "break",
                "message": (
                    f"🧘 {session_min} min se kaam kar rahe ho! "
                    f"Chhota break lo.\n💪 Exercise: {exercises}"
                ),
                "priority": "high",
            })
            self._last_break_reminder = now

        return reminders

    def _get_exercise_suggestion(self) -> str:
        """Get a random exercise suggestion."""
        exercises = [
            "5 neck rotations (dono taraf)",
            "10 shoulder shrugs",
            "Khade ho jao aur 30 sec stretch karo",
            "5 deep breaths — 4 sec inhale, 4 sec hold, 4 sec exhale",
            "Wrist rotations — 10 dono haath",
            "Stand up, touch your toes, hold 10 sec",
            "20 sec wall push-ups",
            "Eye exercises: upar, niche, left, right — 5 times",
            "Chair squats — 10 reps",
            "Walk around for 2 minutes",
        ]
        import random
        return random.choice(exercises)

    # ══════════════════════════════════════════════════════════
    # ── WATER TRACKING ──
    # ══════════════════════════════════════════════════════════
    def log_water(self, glasses: int = 1) -> str:
        """Log water intake."""
        today = self._today()
        current = self._data.setdefault("daily_water", {}).get(today, 0)
        self._data["daily_water"][today] = current + glasses
        self._water_count += glasses
        self._last_water_reminder = time.time()  # Reset timer
        self._save_data()
        total = self._data["daily_water"][today]
        return f"💧 {glasses} glass paani logged! Aaj total: {total} glasses"

    def get_water_status(self) -> str:
        """Get today's water intake status."""
        today = self._today()
        total = self._data.get("daily_water", {}).get(today, 0)
        goal = 8  # glasses per day
        remaining = max(0, goal - total)
        bar = "💧" * min(total, goal) + "⬜" * remaining
        return f"Water today: {total}/{goal} glasses\n{bar}"

    # ══════════════════════════════════════════════════════════
    # ── BREAK TRACKING ──
    # ══════════════════════════════════════════════════════════
    def log_break(self, minutes: int = 5) -> str:
        """Log a break taken."""
        today = self._today()
        breaks = self._data.setdefault("daily_breaks", {}).get(today, [])
        breaks.append({
            "time": datetime.now().strftime("%H:%M"),
            "duration": minutes,
        })
        self._data["daily_breaks"][today] = breaks
        self._last_break_reminder = time.time()  # Reset timer
        self._session_start = time.time()  # Reset session
        self._save_data()
        return f"🧘 {minutes} min break logged! Total breaks today: {len(breaks)}"

    # ══════════════════════════════════════════════════════════
    # ── HEALTH SUMMARY ──
    # ══════════════════════════════════════════════════════════
    def get_daily_summary(self) -> str:
        """Get comprehensive daily health summary."""
        today = self._today()
        water = self._data.get("daily_water", {}).get(today, 0)
        breaks = self._data.get("daily_breaks", {}).get(today, [])
        posture_alerts = len(self._data.get("posture_alerts", {}).get(today, []))
        eye_alerts = len(self._data.get("eye_strain_alerts", {}).get(today, []))

        session_hours = (time.time() - self._session_start) / 3600

        lines = [
            "📊 Health Summary — " + today,
            f"💧 Water: {water}/8 glasses",
            f"🧘 Breaks: {len(breaks)} taken",
            f"🪑 Posture alerts: {posture_alerts}",
            f"👁️ Eye reminders: {eye_alerts}",
            f"⏱️ Current session: {session_hours:.1f} hours",
        ]

        # Tips
        if water < 4:
            lines.append("\n⚠️ Paani kam pi rahe ho! Abhi ek glass piyo.")
        if len(breaks) < 2 and session_hours > 2:
            lines.append("⚠️ Break lena chahiye! Bahut der se kaam kar rahe ho.")
        if posture_alerts > 3:
            lines.append("⚠️ Posture pe dhyan do Boss, bahut baar alert aaya.")

        return "\n".join(lines)

    def update_settings(self, water_min: int = None, break_min: int = None,
                        eye_min: int = None, posture_min: int = None) -> str:
        """Update health monitor intervals."""
        if water_min:
            self._water_interval = water_min
        if break_min:
            self._break_interval = break_min
        if eye_min:
            self._eye_interval = eye_min
        if posture_min:
            self._posture_interval = posture_min

        return (
            f"⚙️ Health settings updated:\n"
            f"  💧 Water: every {self._water_interval} min\n"
            f"  🧘 Break: every {self._break_interval} min\n"
            f"  👁️ Eye: every {self._eye_interval} min\n"
            f"  🪑 Posture: every {self._posture_interval} min"
        )

    def get_status(self) -> dict:
        """Get health monitor status."""
        now = time.time()
        return {
            "monitoring": True,
            "water_today": self._data.get("daily_water", {}).get(self._today(), 0),
            "next_water_min": max(0, int((self._water_interval * 60 - (now - self._last_water_reminder)) / 60)),
            "next_break_min": max(0, int((self._break_interval * 60 - (now - self._last_break_reminder)) / 60)),
            "next_eye_min": max(0, int((self._eye_interval * 60 - (now - self._last_eye_reminder)) / 60)),
            "session_hours": round((now - self._session_start) / 3600, 1),
        }
