"""
JARVIS GOAT — Phase 12: Emotion AI & Wellness Engine
Detect emotions from face (camera) + voice tone.
Track mood, posture, screen time, and prevent burnout.

Features:
  - Facial emotion detection (happy, sad, angry, surprised, tired, neutral)
  - Mood journaling with auto-logging
  - Posture monitoring via MediaPipe Pose
  - Screen time tracking + eye strain alerts
  - Burnout prevention system
  - Daily/weekly wellness reports
"""

import os
import json
import time
import math
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter
from typing import Optional

from utils.logger import logger

try:
    import cv2
    import numpy as np
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    import mediapipe as mp
    _test = mp.solutions.pose  # Verify solutions is available
    _MP = True
except (ImportError, AttributeError):
    _MP = False

# ── Storage ──
DATA_DIR = Path("data/wellness")
MOOD_DIR = DATA_DIR / "mood_journal"
REPORT_DIR = DATA_DIR / "reports"
MOOD_FILE = DATA_DIR / "current_mood.json"
WELLNESS_FILE = DATA_DIR / "wellness_stats.json"

for d in [DATA_DIR, MOOD_DIR, REPORT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Emotion labels ──
EMOTIONS = ["happy", "sad", "angry", "surprised", "tired", "neutral"]
EMOTION_ICONS = {
    "happy": "😊", "sad": "😢", "angry": "😠",
    "surprised": "😲", "tired": "😴", "neutral": "😐",
    "stressed": "😰", "unknown": "❓",
}


class EmotionAI:
    """
    Phase 12: Emotion AI & Wellness Engine.
    Detects mood, monitors posture and screen time.
    """

    def __init__(self, ollama=None):
        self.ollama = ollama

        # ── MediaPipe models ──
        self._face_mesh = None
        self._pose = None

        if _MP:
            try:
                self._face_mesh = mp.solutions.face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.4,
                )
            except Exception as e:
                logger.warning(f"FaceMesh init failed: {e}")

            try:
                self._pose = mp.solutions.pose.Pose(
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.4,
                )
            except Exception as e:
                logger.warning(f"Pose init failed: {e}")

        # ── State ──
        self._current_emotion = "neutral"
        self._current_confidence = 0.0
        self._emotion_history = []  # list of (timestamp, emotion, confidence)
        self._last_mood_log = 0  # timestamp of last journal entry

        # ── Posture tracking ──
        self._posture_scores = []  # list of (timestamp, score 0-100)
        self._bad_posture_streak = 0  # consecutive bad frames
        self._last_posture_alert = 0

        # ── Screen time ──
        self._session_start = time.time()
        self._last_break_time = time.time()
        self._break_count = 0
        self._screen_time_alerts = 0
        self._last_screen_alert = 0

        # ── Wellness stats ──
        self._wellness = self._load_json(WELLNESS_FILE, {
            "total_screen_hours": 0,
            "total_breaks": 0,
            "mood_counts": {},
            "avg_posture_score": 0,
            "burnout_warnings": 0,
        })

        logger.info("🎭 Emotion AI & Wellness Engine initialized")

    def _load_json(self, path: Path, default=None):
        try:
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
        return default or {}

    def _save_json(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            logger.error(f"Wellness save error: {e}")

    # ════════════════════════════════════════════════════
    # ── FACIAL EMOTION DETECTION ──
    # ════════════════════════════════════════════════════
    def detect_emotion(self, frame) -> dict:
        """
        Detect emotion from facial landmarks geometry.
        Returns: {"emotion": str, "confidence": float, "icon": str}
        """
        if not _CV2 or not _MP or frame is None or self._face_mesh is None:
            return {"emotion": "unknown", "confidence": 0.0, "icon": "❓"}

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self._face_mesh.process(rgb)

            if not results or not results.multi_face_landmarks:
                return {"emotion": "unknown", "confidence": 0.0, "icon": "❓"}

            landmarks = results.multi_face_landmarks[0].landmark
            h, w = frame.shape[:2]

            # Extract key facial measurements
            emotion, confidence = self._analyze_face_geometry(landmarks, w, h)

            self._current_emotion = emotion
            self._current_confidence = confidence

            # Log to history (once per 10 seconds)
            now = time.time()
            if not self._emotion_history or now - self._emotion_history[-1][0] > 10:
                self._emotion_history.append((now, emotion, confidence))
                # Keep last 360 entries (~1 hour of data)
                self._emotion_history = self._emotion_history[-360:]

            # Auto mood journal (every 30 min)
            if now - self._last_mood_log > 1800:
                self._auto_log_mood()
                self._last_mood_log = now

            icon = EMOTION_ICONS.get(emotion, "❓")
            return {"emotion": emotion, "confidence": confidence, "icon": icon}

        except Exception as e:
            logger.debug(f"Emotion detection error: {e}")
            return {"emotion": "unknown", "confidence": 0.0, "icon": "❓"}

    def _analyze_face_geometry(self, landmarks, w, h) -> tuple:
        """
        Analyze facial landmark geometry to determine emotion.
        Uses mouth shape, eye openness, eyebrow position.
        """
        def dist(a, b):
            return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

        # Key landmark indices (MediaPipe FaceMesh)
        # Mouth
        mouth_top = landmarks[13]      # Upper lip
        mouth_bottom = landmarks[14]   # Lower lip
        mouth_left = landmarks[61]     # Left corner
        mouth_right = landmarks[291]   # Right corner

        # Eyes
        left_eye_top = landmarks[159]
        left_eye_bottom = landmarks[145]
        right_eye_top = landmarks[386]
        right_eye_bottom = landmarks[374]

        # Eyebrows
        left_brow = landmarks[70]
        right_brow = landmarks[300]
        left_eye_ref = landmarks[33]
        right_eye_ref = landmarks[263]

        # ── Measurements ──
        mouth_open = dist(mouth_top, mouth_bottom)
        mouth_width = dist(mouth_left, mouth_right)
        mouth_ratio = mouth_open / max(mouth_width, 0.001)

        left_eye_open = dist(left_eye_top, left_eye_bottom)
        right_eye_open = dist(right_eye_top, right_eye_bottom)
        avg_eye_open = (left_eye_open + right_eye_open) / 2

        left_brow_height = left_brow.y - left_eye_ref.y
        right_brow_height = right_brow.y - right_eye_ref.y
        avg_brow = (left_brow_height + right_brow_height) / 2

        # Mouth lip corners relative to center of mouth
        mouth_center_y = (mouth_top.y + mouth_bottom.y) / 2
        left_corner_up = mouth_center_y - mouth_left.y
        right_corner_up = mouth_center_y - mouth_right.y
        smile_score = (left_corner_up + right_corner_up) / 2

        # ── Classification ──
        emotion = "neutral"
        confidence = 0.5

        # Happy: mouth corners up, mouth may be open
        if smile_score > 0.005 and mouth_ratio < 0.5:
            emotion = "happy"
            confidence = min(0.95, 0.5 + smile_score * 30)

        # Surprised: eyebrows raised, mouth open wide
        elif mouth_ratio > 0.35 and avg_brow < -0.02:
            emotion = "surprised"
            confidence = min(0.9, 0.5 + mouth_ratio)

        # Angry: eyebrows lowered, mouth tight
        elif avg_brow > 0.01 and mouth_ratio < 0.15:
            emotion = "angry"
            confidence = min(0.85, 0.5 + avg_brow * 20)

        # Sad: mouth corners down
        elif smile_score < -0.003:
            emotion = "sad"
            confidence = min(0.85, 0.5 + abs(smile_score) * 30)

        # Tired: eyes more closed than normal
        elif avg_eye_open < 0.012:
            emotion = "tired"
            confidence = min(0.8, 0.5 + (0.02 - avg_eye_open) * 20)

        # Neutral: nothing extreme
        else:
            emotion = "neutral"
            confidence = 0.6

        return emotion, round(confidence, 2)

    # ════════════════════════════════════════════════════
    # ── MOOD JOURNALING ──
    # ════════════════════════════════════════════════════
    def _auto_log_mood(self):
        """Auto-log current mood to journal."""
        if not self._emotion_history:
            return

        # Get dominant emotion from last 30 min
        recent = [e for t, e, c in self._emotion_history if time.time() - t < 1800]
        if not recent:
            return

        counts = Counter(recent)
        dominant = counts.most_common(1)[0][0]
        total = len(recent)
        dominant_pct = counts[dominant] / total * 100

        today = datetime.now().strftime("%Y-%m-%d")
        journal_file = MOOD_DIR / f"{today}.json"

        entries = []
        if journal_file.exists():
            try:
                entries = json.loads(journal_file.read_text(encoding="utf-8"))
                if not isinstance(entries, list):
                    entries = [entries]
            except Exception:
                entries = []

        entries.append({
            "time": datetime.now().strftime("%H:%M"),
            "emotion": dominant,
            "confidence": dominant_pct,
            "breakdown": dict(counts),
            "icon": EMOTION_ICONS.get(dominant, "❓"),
        })

        self._save_json(journal_file, entries)

        # Update wellness stats
        mc = self._wellness.get("mood_counts", {})
        mc[dominant] = mc.get(dominant, 0) + 1
        self._wellness["mood_counts"] = mc

    def get_mood_summary(self, date: str = None) -> str:
        """
        Get mood summary for a day.
        'Aaj main kaisa tha?' / 'mood summary de'
        """
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")

        journal_file = MOOD_DIR / f"{date}.json"
        if not journal_file.exists():
            # Use current session data
            if not self._emotion_history:
                return "Abhi enough mood data nahi hai. Camera on rakhiye kuch der."

            recent = [e for t, e, c in self._emotion_history]
            counts = Counter(recent)
            total = len(recent)
            dominant = counts.most_common(1)[0][0]

            lines = [
                f"🎭 Today's Mood Summary",
                f"{'═' * 30}",
                f"  Dominant mood: {EMOTION_ICONS.get(dominant, '❓')} {dominant.upper()}",
            ]
            for emo, cnt in counts.most_common():
                pct = cnt / total * 100
                bar = "█" * int(pct / 5)
                lines.append(f"  {EMOTION_ICONS.get(emo, '❓')} {emo:12s} {bar} {pct:.0f}%")

            return "\n".join(lines)

        try:
            entries = json.loads(journal_file.read_text(encoding="utf-8"))
            if not entries:
                return f"No mood data for {date}."

            # Aggregate
            all_emotions = []
            for e in entries:
                breakdown = e.get("breakdown", {})
                for emo, cnt in breakdown.items():
                    all_emotions.extend([emo] * cnt)

            counts = Counter(all_emotions)
            total = len(all_emotions)
            dominant = counts.most_common(1)[0][0]

            lines = [
                f"🎭 Mood Summary — {date}",
                f"{'═' * 30}",
                f"  Dominant: {EMOTION_ICONS.get(dominant, '❓')} {dominant.upper()}",
                f"  Entries: {len(entries)} mood checkpoints",
                "",
                "  Timeline:",
            ]

            for e in entries:
                icon = e.get("icon", "❓")
                lines.append(f"    {e.get('time', '?')} — {icon} {e.get('emotion', '?')}")

            lines.append(f"\n  Breakdown:")
            for emo, cnt in counts.most_common():
                pct = cnt / total * 100
                bar = "█" * int(pct / 5)
                lines.append(f"    {EMOTION_ICONS.get(emo, '❓')} {emo:12s} {bar} {pct:.0f}%")

            return "\n".join(lines)

        except Exception as e:
            return f"Mood journal read error: {e}"

    # ════════════════════════════════════════════════════
    # ── POSTURE MONITORING ──
    # ════════════════════════════════════════════════════
    def check_posture(self, frame) -> dict:
        """
        Check posture using MediaPipe Pose.
        Returns: {"score": 0-100, "status": str, "alert": str or None}
        """
        if not _CV2 or not _MP or frame is None or self._pose is None:
            return {"score": 100, "status": "unknown", "alert": None}

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self._pose.process(rgb)

            if not results or not results.pose_landmarks:
                return {"score": 100, "status": "not_detected", "alert": None}

            lms = results.pose_landmarks.landmark
            PL = mp.solutions.pose.PoseLandmark

            # Get key landmarks
            nose = lms[PL.NOSE]
            left_shoulder = lms[PL.LEFT_SHOULDER]
            right_shoulder = lms[PL.RIGHT_SHOULDER]
            left_ear = lms[PL.LEFT_EAR]
            right_ear = lms[PL.RIGHT_EAR]

            # Check visibility
            if (left_shoulder.visibility < 0.5 or right_shoulder.visibility < 0.5 or
                    nose.visibility < 0.5):
                return {"score": 100, "status": "partial_view", "alert": None}

            # ── Posture Scoring ──
            score = 100

            # 1. Shoulder alignment (should be level)
            shoulder_diff = abs(left_shoulder.y - right_shoulder.y)
            if shoulder_diff > 0.05:
                score -= int(shoulder_diff * 200)

            # 2. Head forward tilt (nose should be above shoulders)
            shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
            head_forward = nose.y - shoulder_mid_y
            if head_forward > 0.1:  # Head too far forward/down
                score -= int((head_forward - 0.1) * 300)

            # 3. Head tilt (ear alignment)
            if left_ear.visibility > 0.5 and right_ear.visibility > 0.5:
                ear_diff = abs(left_ear.y - right_ear.y)
                if ear_diff > 0.03:
                    score -= int(ear_diff * 200)

            score = max(0, min(100, score))

            # Track posture
            now = time.time()
            self._posture_scores.append((now, score))
            self._posture_scores = [(t, s) for t, s in self._posture_scores
                                     if now - t < 3600]  # Keep 1 hour

            # Alert logic
            alert = None
            status = "good"

            if score < 50:
                self._bad_posture_streak += 1
                status = "poor"
                # Alert every 5 minutes if posture is bad
                if (self._bad_posture_streak > 150 and
                        now - self._last_posture_alert > 300):
                    alert = "Boss, seedha baithiye! Posture kaafi der se kharab hai."
                    self._last_posture_alert = now
                    self._bad_posture_streak = 0
            elif score < 70:
                status = "fair"
                self._bad_posture_streak += 1
            else:
                self._bad_posture_streak = max(0, self._bad_posture_streak - 2)
                status = "good"

            return {"score": score, "status": status, "alert": alert}

        except Exception as e:
            logger.debug(f"Posture check error: {e}")
            return {"score": 100, "status": "error", "alert": None}

    # ════════════════════════════════════════════════════
    # ── SCREEN TIME & EYE STRAIN ──
    # ════════════════════════════════════════════════════
    def check_screen_time(self) -> dict:
        """
        Check screen time and eye strain.
        Returns: {"hours": float, "alert": str or None, "breaks": int}
        """
        now = time.time()
        total_min = (now - self._session_start) / 60
        since_break = (now - self._last_break_time) / 60

        alert = None

        # Alert after 2 hours continuous without break
        if since_break > 120 and now - self._last_screen_alert > 600:
            alert = (f"Boss, {since_break:.0f} min se continuous screen dekh rahe ho! "
                     f"20 second ke liye door dekho — 20-20-20 rule.")
            self._last_screen_alert = now
            self._screen_time_alerts += 1

        # Alert after 1 hour
        elif since_break > 60 and now - self._last_screen_alert > 600:
            alert = f"1 hour ho gaya, thoda break lo Boss. {self._break_count} breaks liye aaj."
            self._last_screen_alert = now

        # Blue light reminder after sunset
        hour = datetime.now().hour
        if hour >= 20 and now - self._last_screen_alert > 1800:
            alert = "Raat ho gayi hai, screen ki brightness kam karo aur blue light filter on karo."
            self._last_screen_alert = now

        return {
            "hours": round(total_min / 60, 1),
            "minutes_since_break": round(since_break),
            "breaks_today": self._break_count,
            "alert": alert,
        }

    def log_break(self):
        """Log that user took a break."""
        self._last_break_time = time.time()
        self._break_count += 1
        self._wellness["total_breaks"] = self._wellness.get("total_breaks", 0) + 1
        self._save_json(WELLNESS_FILE, self._wellness)
        return f"Break logged! Aaj total {self._break_count} breaks liye. Good job, Boss!"

    # ════════════════════════════════════════════════════
    # ── BURNOUT PREVENTION ──
    # ════════════════════════════════════════════════════
    def check_burnout_risk(self) -> dict:
        """
        Assess burnout risk based on mood + screen time.
        Returns: {"risk": 0-100, "level": str, "suggestion": str}
        """
        risk = 0
        suggestions = []

        # Screen time factor
        screen_hours = (time.time() - self._session_start) / 3600
        if screen_hours > 6:
            risk += 30
            suggestions.append("6+ ghante screen pe! Long break zaroori hai.")
        elif screen_hours > 4:
            risk += 15
            suggestions.append("4+ ghante ho gaye, thoda rest karo.")

        # Break factor
        since_break = (time.time() - self._last_break_time) / 60
        if since_break > 120:
            risk += 25
            suggestions.append("2 ghante se break nahi liya!")
        elif since_break > 60:
            risk += 10

        # Mood factor
        if self._emotion_history:
            recent = [e for t, e, c in self._emotion_history
                      if time.time() - t < 3600]
            if recent:
                negative = sum(1 for e in recent if e in ("sad", "angry", "tired", "stressed"))
                neg_pct = negative / len(recent)
                if neg_pct > 0.6:
                    risk += 30
                    suggestions.append("Mood kaafi negative hai, kuch fun karo!")
                elif neg_pct > 0.3:
                    risk += 15

        # Posture factor
        if self._posture_scores:
            recent_posture = [s for t, s in self._posture_scores
                              if time.time() - t < 3600]
            if recent_posture:
                avg_posture = sum(recent_posture) / len(recent_posture)
                if avg_posture < 50:
                    risk += 15
                    suggestions.append("Posture kharab hai, seedha baitho.")

        risk = min(100, risk)

        if risk >= 70:
            level = "HIGH"
        elif risk >= 40:
            level = "MODERATE"
        else:
            level = "LOW"

        suggestion = suggestions[0] if suggestions else "Sab theek hai, keep going Boss!"

        return {"risk": risk, "level": level, "suggestion": suggestion}

    # ════════════════════════════════════════════════════
    # ── WELLNESS REPORT ──
    # ════════════════════════════════════════════════════
    def get_health_report(self) -> str:
        """Full daily wellness/health report."""
        screen = self.check_screen_time()
        burnout = self.check_burnout_risk()

        # Current mood
        mood_icon = EMOTION_ICONS.get(self._current_emotion, "❓")

        # Average posture
        avg_posture = 0
        if self._posture_scores:
            recent = [s for t, s in self._posture_scores if time.time() - t < 3600]
            avg_posture = sum(recent) / max(len(recent), 1) if recent else 0

        # Mood distribution
        mood_dist = ""
        if self._emotion_history:
            recent = [e for t, e, c in self._emotion_history if time.time() - t < 3600]
            counts = Counter(recent)
            total = len(recent)
            if total > 0:
                parts = []
                for emo, cnt in counts.most_common(3):
                    pct = cnt / total * 100
                    parts.append(f"{EMOTION_ICONS.get(emo, '?')} {emo} {pct:.0f}%")
                mood_dist = " | ".join(parts)

        lines = [
            "🏥 JARVIS Health & Wellness Report",
            "═" * 35,
            f"  🎭 Current Mood: {mood_icon} {self._current_emotion.upper()}",
            f"  📊 Mood (1hr): {mood_dist or 'No data'}",
            f"",
            f"  🖥  Screen Time: {screen['hours']} hours",
            f"  ⏸  Since Last Break: {screen['minutes_since_break']} min",
            f"  ☕ Breaks Today: {screen['breaks_today']}",
            f"",
            f"  🧘 Avg Posture: {avg_posture:.0f}/100 "
            f"({'Good' if avg_posture >= 70 else 'Fair' if avg_posture >= 50 else 'Poor'})",
            f"",
            f"  🔥 Burnout Risk: {burnout['risk']}% ({burnout['level']})",
            f"  💡 Tip: {burnout['suggestion']}",
        ]

        return "\n".join(lines)

    @property
    def current_emotion(self) -> str:
        return self._current_emotion

    @property
    def current_icon(self) -> str:
        return EMOTION_ICONS.get(self._current_emotion, "❓")

    def shutdown(self):
        """Save wellness data on shutdown."""
        try:
            screen_hrs = (time.time() - self._session_start) / 3600
            self._wellness["total_screen_hours"] = round(
                self._wellness.get("total_screen_hours", 0) + screen_hrs, 2)

            if self._posture_scores:
                scores = [s for _, s in self._posture_scores]
                self._wellness["avg_posture_score"] = round(sum(scores) / len(scores))

            self._auto_log_mood()
            self._save_json(WELLNESS_FILE, self._wellness)
            logger.info("🎭 Emotion AI shutdown — data saved")
        except Exception as e:
            logger.error(f"Emotion AI shutdown error: {e}")
