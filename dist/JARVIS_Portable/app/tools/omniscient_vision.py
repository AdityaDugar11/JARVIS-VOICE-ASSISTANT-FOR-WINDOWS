"""
JARVIS GOAT — Phase 3: Omniscient Vision System
Continuous visual awareness with ambient analysis, object memory,
fatigue detection, gesture control, and scene understanding.

Features:
  - Ambient vision: always-on camera analysis when enabled
  - Fatigue/stress detection → suggest breaks, play music
  - Object memory: remember where things were last seen
  - Person counting: private vs group mode
  - Scene understanding: describe what's visible
  - Gesture control: hand gestures to control JARVIS
"""

import asyncio
import os
import json
import time
import threading
from datetime import datetime
from typing import Optional, Dict, List, Callable

from utils.logger import logger

try:
    import cv2
    import numpy as np
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    import mediapipe as mp
    # Actually try accessing mp.solutions to verify it works
    _test_hands = mp.solutions.hands
    _test_face = mp.solutions.face_mesh
    _MEDIAPIPE = True
    logger.info(f"MediaPipe {mp.__version__} loaded (hands + face_mesh)")
except (ImportError, AttributeError, Exception) as e:
    _MEDIAPIPE = False
    try:
        logger.warning(f"MediaPipe not available: {e}")
    except Exception:
        pass

# ── Paths ────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VISION_DB_FILE = os.path.join(PROJECT_ROOT, "data", "vision", "vision_memory.json")
OBJECT_IMAGES_DIR = os.path.join(PROJECT_ROOT, "data", "vision", "objects")
MOOD_LOG_FILE = os.path.join(PROJECT_ROOT, "data", "vision", "mood_log.json")


class OmniscientVision:
    """
    Phase 3: Continuous visual awareness system.
    Ambient vision + fatigue detection + object memory + gesture control.
    """

    def __init__(self, face_memory=None, ollama=None):
        self.face_memory = face_memory
        self.ollama = ollama  # OllamaClient for vision model queries

        # State
        self.is_active = False
        self._ambient_running = False
        self._analysis_interval = 15  # seconds between ambient analyses
        self._last_analysis = 0
        self._gesture_enabled = False
        self._gesture_running = False

        # Detection state
        self._current_mood = "neutral"
        self._fatigue_level = 0  # 0-100
        self._stress_level = 0   # 0-100
        self._person_count = 0
        self._is_group_mode = False

        # Object memory
        self._object_memory: Dict[str, dict] = {}

        # Mood log
        self._mood_log: List[dict] = []

        # Gesture callbacks
        self._gesture_callbacks: Dict[str, Callable] = {}

        # MediaPipe hands (for gesture control)
        self._hands = None
        self._face_mesh = None
        self._mp_hands = None
        self._mp_face_mesh = None
        self._mp_drawing = None
        if _MEDIAPIPE:
            try:
                self._mp_hands = mp.solutions.hands
                self._mp_face_mesh = mp.solutions.face_mesh
                self._mp_drawing = mp.solutions.drawing_utils
            except Exception as e:
                logger.warning(f"MediaPipe solutions init error: {e}")

        # Load persisted data
        os.makedirs(os.path.dirname(VISION_DB_FILE), exist_ok=True)
        os.makedirs(OBJECT_IMAGES_DIR, exist_ok=True)
        self._load_data()

    # ── Data Persistence ─────────────────────────────────────
    def _load_data(self):
        """Load vision memory from disk."""
        try:
            if os.path.exists(VISION_DB_FILE):
                with open(VISION_DB_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self._object_memory = data.get("objects", {})
                logger.info(f"Vision memory loaded: {len(self._object_memory)} objects")
        except Exception as e:
            logger.error(f"Vision memory load error: {e}")

        try:
            if os.path.exists(MOOD_LOG_FILE):
                with open(MOOD_LOG_FILE, 'r', encoding='utf-8') as f:
                    self._mood_log = json.load(f)
        except Exception:
            self._mood_log = []

    def _save_data(self):
        """Save vision memory to disk."""
        try:
            with open(VISION_DB_FILE, 'w', encoding='utf-8') as f:
                json.dump({"objects": self._object_memory}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Vision memory save error: {e}")

    def _save_mood(self):
        """Save mood log to disk."""
        try:
            with open(MOOD_LOG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._mood_log[-500:], f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Mood log save error: {e}")

    # ── Ambient Vision Control ───────────────────────────────
    async def start_ambient(self) -> str:
        """Start continuous visual awareness."""
        if self.is_active:
            return "Ambient vision already active, Boss!"
        self.is_active = True
        self._ambient_running = True
        logger.info("Ambient vision started")
        return "👁️ Ambient vision activated! Main ab continuously monitor karunga."

    async def stop_ambient(self) -> str:
        """Stop ambient vision."""
        self.is_active = False
        self._ambient_running = False
        logger.info("Ambient vision stopped")
        return "Ambient vision deactivated."

    # ── Core Analysis (called from dashboard camera loop) ────
    async def analyze_frame(self, frame) -> Optional[dict]:
        """
        Analyze a camera frame for ambient awareness.
        Returns analysis results or None if too soon.
        Called periodically from dashboard camera loop.
        """
        if not self.is_active or frame is None:
            return None

        now = time.time()
        if now - self._last_analysis < self._analysis_interval:
            return None
        self._last_analysis = now

        results = {}

        # 1. Person counting + face detection
        if _CV2:
            results["faces"] = self._detect_faces_count(frame)
            self._person_count = results["faces"]
            self._is_group_mode = self._person_count > 1

        # 2. Fatigue detection (eye aspect ratio, yawning)
        if _MEDIAPIPE:
            fatigue = self._detect_fatigue(frame)
            results["fatigue"] = fatigue
            self._fatigue_level = fatigue.get("fatigue_level", 0)
            self._stress_level = fatigue.get("stress_level", 0)

        # 3. Mood detection (basic — from face expressions)
        mood = self._estimate_mood(frame)
        results["mood"] = mood
        self._current_mood = mood

        # Log mood
        self._mood_log.append({
            "timestamp": datetime.now().isoformat(),
            "mood": mood,
            "fatigue": self._fatigue_level,
            "person_count": self._person_count,
        })
        if len(self._mood_log) % 10 == 0:
            self._save_mood()

        return results

    # ── Face Count ───────────────────────────────────────────
    def _detect_faces_count(self, frame) -> int:
        """Count number of faces in frame."""
        if not _CV2:
            return 0
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            )
            faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
            return len(faces)
        except Exception:
            return 0

    # ── Fatigue Detection ────────────────────────────────────
    def _detect_fatigue(self, frame) -> dict:
        """
        Detect fatigue using MediaPipe Face Mesh.
        Checks eye aspect ratio (EAR) for drowsiness.
        """
        result = {"fatigue_level": 0, "stress_level": 0, "yawning": False, "eyes_droopy": False}
        if not _MEDIAPIPE or not self._mp_face_mesh:
            return result

        try:
            if self._face_mesh is None:
                try:
                    self._face_mesh = self._mp_face_mesh.FaceMesh(
                        max_num_faces=1,
                        refine_landmarks=False,
                        min_detection_confidence=0.5,
                        min_tracking_confidence=0.5,
                    )
                except Exception:
                    # Fallback without refine_landmarks
                    self._face_mesh = self._mp_face_mesh.FaceMesh(
                        max_num_faces=1,
                        min_detection_confidence=0.5,
                        min_tracking_confidence=0.5,
                    )

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_results = self._face_mesh.process(rgb)

            if face_results.multi_face_landmarks:
                landmarks = face_results.multi_face_landmarks[0]
                h, w = frame.shape[:2]

                # Eye Aspect Ratio (EAR) - left eye
                # Landmarks: 33, 160, 158, 133, 153, 145 (left eye)
                left_eye = self._compute_ear(landmarks, [33, 160, 158, 133, 153, 145], h, w)
                # Right eye: 362, 385, 387, 263, 373, 380
                right_eye = self._compute_ear(landmarks, [362, 385, 387, 263, 373, 380], h, w)

                avg_ear = (left_eye + right_eye) / 2.0

                if avg_ear < 0.2:
                    result["eyes_droopy"] = True
                    result["fatigue_level"] = min(100, int((0.25 - avg_ear) * 400))
                elif avg_ear < 0.25:
                    result["fatigue_level"] = min(50, int((0.3 - avg_ear) * 200))

                # Mouth aspect ratio for yawning
                # Lips: 13 (top), 14 (bottom), 78 (left), 308 (right)
                mouth_ar = self._compute_mouth_ar(landmarks, [13, 14, 78, 308], h, w)
                if mouth_ar > 0.6:
                    result["yawning"] = True
                    result["fatigue_level"] = max(result["fatigue_level"], 70)

                # Stress: based on brow position
                # If brows are lowered/furrowed
                brow_dist = self._compute_brow_dist(landmarks, h, w)
                if brow_dist < 0.03:
                    result["stress_level"] = 60
                elif brow_dist < 0.04:
                    result["stress_level"] = 30

        except Exception as e:
            logger.debug(f"Fatigue detection error: {e}")

        return result

    def _compute_ear(self, landmarks, indices, h, w) -> float:
        """Compute Eye Aspect Ratio."""
        try:
            pts = []
            for idx in indices:
                lm = landmarks.landmark[idx]
                pts.append((lm.x * w, lm.y * h))

            # EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)
            vertical1 = ((pts[1][0]-pts[5][0])**2 + (pts[1][1]-pts[5][1])**2)**0.5
            vertical2 = ((pts[2][0]-pts[4][0])**2 + (pts[2][1]-pts[4][1])**2)**0.5
            horizontal = ((pts[0][0]-pts[3][0])**2 + (pts[0][1]-pts[3][1])**2)**0.5
            if horizontal == 0:
                return 0.3
            return (vertical1 + vertical2) / (2.0 * horizontal)
        except Exception:
            return 0.3

    def _compute_mouth_ar(self, landmarks, indices, h, w) -> float:
        """Compute Mouth Aspect Ratio for yawning detection."""
        try:
            pts = []
            for idx in indices:
                lm = landmarks.landmark[idx]
                pts.append((lm.x * w, lm.y * h))
            vertical = ((pts[0][0]-pts[1][0])**2 + (pts[0][1]-pts[1][1])**2)**0.5
            horizontal = ((pts[2][0]-pts[3][0])**2 + (pts[2][1]-pts[3][1])**2)**0.5
            if horizontal == 0:
                return 0
            return vertical / horizontal
        except Exception:
            return 0

    def _compute_brow_dist(self, landmarks, h, w) -> float:
        """Compute distance between brows (for stress detection)."""
        try:
            # Left brow center: 107, Right brow center: 336
            left = landmarks.landmark[107]
            right = landmarks.landmark[336]
            # Eye center (between eyes): 168
            center = landmarks.landmark[168]
            # Distance from brow to eye center (normalized)
            dist = abs(left.y - center.y)
            return dist
        except Exception:
            return 0.05

    def _estimate_mood(self, frame) -> str:
        """
        Estimate mood from fatigue/stress levels.
        Basic heuristic — can be enhanced with expression model.
        """
        if self._fatigue_level > 70:
            return "tired"
        elif self._fatigue_level > 40:
            return "slightly_tired"
        elif self._stress_level > 50:
            return "stressed"
        elif self._stress_level > 25:
            return "focused"
        else:
            return "neutral"

    # ── Object Memory ────────────────────────────────────────
    async def remember_object(self, object_name: str, location: str = "",
                               frame=None) -> str:
        """
        Remember an object and where it was last seen.
        """
        object_key = object_name.lower().strip()
        now = datetime.now()

        self._object_memory[object_key] = {
            "name": object_name,
            "location": location or "desk area (camera view)",
            "last_seen": now.isoformat(),
            "last_seen_friendly": now.strftime("%I:%M %p, %B %d"),
            "times_tracked": self._object_memory.get(object_key, {}).get("times_tracked", 0) + 1,
        }

        # Save image if frame available
        if frame is not None and _CV2:
            img_path = os.path.join(OBJECT_IMAGES_DIR, f"{object_key.replace(' ', '_')}_last.jpg")
            cv2.imwrite(img_path, frame)
            self._object_memory[object_key]["image_path"] = img_path

        self._save_data()
        logger.info(f"Object remembered: {object_name} at {location}")
        return f"✅ {object_name} yaad kar liya! Location: {location or 'camera view'}. Time: {now.strftime('%I:%M %p')}"

    async def find_object(self, object_name: str) -> str:
        """Find where an object was last seen."""
        object_key = object_name.lower().strip()

        if object_key in self._object_memory:
            obj = self._object_memory[object_key]
            location = obj.get("location", "unknown")
            last_seen = obj.get("last_seen_friendly", "unknown")
            times = obj.get("times_tracked", 1)
            return (
                f"📍 {obj['name']} was last seen at: {location}\n"
                f"   Time: {last_seen}\n"
                f"   (Tracked {times} times)"
            )

        return f"🤔 '{object_name}' yaad nahi hai mujhe. Agar dikhao toh yaad kar lunga!"

    async def list_objects(self) -> str:
        """List all remembered objects."""
        if not self._object_memory:
            return "Abhi tak koi object track nahi kiya, Boss."

        lines = ["📦 Tracked Objects:"]
        for key, obj in self._object_memory.items():
            name = obj["name"]
            location = obj.get("location", "unknown")
            last = obj.get("last_seen_friendly", "?")
            lines.append(f"  • {name} — {location} (last: {last})")

        return "\n".join(lines)

    async def forget_object(self, object_name: str) -> str:
        """Remove an object from memory."""
        object_key = object_name.lower().strip()
        if object_key in self._object_memory:
            del self._object_memory[object_key]
            self._save_data()
            return f"{object_name} ko memory se hata diya."
        return f"{object_name} memory mein tha hi nahi."

    # ── Gesture Control ──────────────────────────────────────
    async def start_gesture_control(self) -> str:
        """Enable gesture control."""
        if not _MEDIAPIPE or not self._mp_hands:
            return "MediaPipe not available. Install/upgrade: pip install mediapipe --upgrade"
        self._gesture_enabled = True
        self._gesture_running = True
        if self._hands is None:
            self._hands = self._mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5,
            )
        logger.info("Gesture control enabled")
        return "🤚 Gesture control activated! Ab haath ke gestures se control kar sakte ho."

    async def stop_gesture_control(self) -> str:
        """Disable gesture control."""
        self._gesture_enabled = False
        self._gesture_running = False
        logger.info("Gesture control disabled")
        return "Gesture control deactivated."

    def register_gesture_callback(self, gesture_name: str, callback: Callable):
        """Register a callback for a specific gesture."""
        self._gesture_callbacks[gesture_name] = callback

    def detect_gesture(self, frame) -> Optional[str]:
        """
        Detect hand gesture from a frame.
        Returns gesture name: "thumbs_up", "stop", "point_up", "point_down", "fist", "call"
        """
        if not self._gesture_enabled or not _MEDIAPIPE or self._hands is None or not self._mp_hands:
            return None

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self._hands.process(rgb)

            if not results.multi_hand_landmarks:
                return None

            hand = results.multi_hand_landmarks[0]
            gesture = self._classify_gesture(hand)

            if gesture and gesture in self._gesture_callbacks:
                try:
                    self._gesture_callbacks[gesture]()
                except Exception as e:
                    logger.debug(f"Gesture callback error: {e}")

            return gesture

        except Exception as e:
            logger.debug(f"Gesture detection error: {e}")
            return None

    def _classify_gesture(self, hand_landmarks) -> Optional[str]:
        """
        Classify hand gesture from landmarks.
        Uses finger tip positions relative to joints.
        """
        try:
            lm = hand_landmarks.landmark

            # Finger tip and pip (middle joint) indices
            # Thumb: tip=4, ip=3
            # Index: tip=8, pip=6
            # Middle: tip=12, pip=10
            # Ring: tip=16, pip=14
            # Pinky: tip=20, pip=18

            # Check which fingers are up
            fingers_up = []

            # Thumb (check x-distance from palm)
            thumb_tip = lm[4]
            thumb_ip = lm[3]
            wrist = lm[0]
            # Thumb up if tip is above ip
            thumb_is_up = thumb_tip.y < thumb_ip.y
            fingers_up.append(thumb_is_up)

            # Other fingers: tip above pip means finger is up
            for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                fingers_up.append(lm[tip].y < lm[pip].y)

            thumb, index, middle, ring, pinky = fingers_up

            # Classify gestures
            if thumb and not index and not middle and not ring and not pinky:
                return "thumbs_up"  # 👍

            if not thumb and not index and not middle and not ring and not pinky:
                return "fist"  # ✊

            if all(fingers_up):
                return "stop"  # ✋

            if not thumb and index and not middle and not ring and not pinky:
                # Check if pointing up or down
                if lm[8].y < lm[6].y:
                    return "point_up"  # ☝️
                else:
                    return "point_down"  # 👇

            if thumb and not index and not middle and not ring and pinky:
                return "call"  # 🤙

            return None

        except Exception:
            return None

    # ── Scene Understanding (Vision Model) ───────────────────
    async def describe_scene(self, frame=None) -> str:
        """Describe what's visible in the camera/frame using vision model."""
        if frame is None:
            return "Frame nahi mila. Camera on karo."

        if not self.ollama:
            return "Vision model not connected."

        try:
            import base64
            _, buffer = cv2.imencode('.jpg', frame)
            b64_image = base64.b64encode(buffer).decode('utf-8')

            response = await self.ollama.chat(
                messages=[{
                    "role": "user",
                    "content": "Describe what you see in detail. Include: people present, objects visible, activities happening, environment/lighting. Be specific and concise.",
                    "images": [b64_image],
                }],
                model="qwen3-vl:235b-cloud",
            )
            return response or "Scene analyze nahi ho payi."
        except Exception as e:
            logger.error(f"Scene description error: {e}")
            return f"Scene analysis error: {e}"

    async def read_document(self, frame=None) -> str:
        """Read text from a document/paper/whiteboard visible in camera."""
        if frame is None:
            return "Frame nahi mila. Camera on karo."

        if not self.ollama:
            return "Vision model not connected."

        try:
            import base64
            _, buffer = cv2.imencode('.jpg', frame)
            b64_image = base64.b64encode(buffer).decode('utf-8')

            response = await self.ollama.chat(
                messages=[{
                    "role": "user",
                    "content": "Read and extract ALL text visible in this image. If it's handwritten, transcribe it carefully. If it's a document, preserve the formatting. If it's a whiteboard, capture all content.",
                    "images": [b64_image],
                }],
                model="qwen3-vl:235b-cloud",
            )
            return response or "Text read nahi ho paya."
        except Exception as e:
            logger.error(f"Document read error: {e}")
            return f"Document read error: {e}"

    async def scan_receipt(self, frame=None) -> str:
        """Scan and parse a receipt from camera."""
        if frame is None:
            return "Frame nahi mila. Camera on karo."

        if not self.ollama:
            return "Vision model not connected."

        try:
            import base64
            _, buffer = cv2.imencode('.jpg', frame)
            b64_image = base64.b64encode(buffer).decode('utf-8')

            response = await self.ollama.chat(
                messages=[{
                    "role": "user",
                    "content": "This is a receipt/bill. Extract: Store/vendor name, Date, Individual items with prices, Total amount, Payment method (if visible). Format neatly.",
                    "images": [b64_image],
                }],
                model="qwen3-vl:235b-cloud",
            )
            return response or "Receipt scan nahi ho paya."
        except Exception as e:
            logger.error(f"Receipt scan error: {e}")
            return f"Receipt scan error: {e}"

    # ── Status ───────────────────────────────────────────────
    def get_awareness_status(self) -> dict:
        """Get current awareness state."""
        return {
            "ambient_active": self.is_active,
            "gesture_enabled": self._gesture_enabled,
            "current_mood": self._current_mood,
            "fatigue_level": self._fatigue_level,
            "stress_level": self._stress_level,
            "person_count": self._person_count,
            "group_mode": self._is_group_mode,
            "tracked_objects": len(self._object_memory),
            "mood_log_entries": len(self._mood_log),
        }

    async def get_mood_summary(self) -> str:
        """Get daily mood summary."""
        if not self._mood_log:
            return "Aaj ka mood log abhi empty hai. Ambient vision on karo."

        today = datetime.now().strftime("%Y-%m-%d")
        today_entries = [e for e in self._mood_log if e["timestamp"].startswith(today)]

        if not today_entries:
            return "Aaj ka koi mood data nahi hai abhi."

        # Count moods
        mood_counts = {}
        for entry in today_entries:
            mood = entry.get("mood", "unknown")
            mood_counts[mood] = mood_counts.get(mood, 0) + 1

        total = len(today_entries)
        lines = [f"📊 Aaj ka Mood Summary ({total} readings):"]
        mood_emojis = {
            "neutral": "😐", "focused": "🎯", "tired": "😴",
            "slightly_tired": "🥱", "stressed": "😰",
        }
        for mood, count in sorted(mood_counts.items(), key=lambda x: -x[1]):
            pct = count / total * 100
            emoji = mood_emojis.get(mood, "🔵")
            lines.append(f"  {emoji} {mood}: {pct:.0f}% ({count}x)")

        avg_fatigue = sum(e.get("fatigue", 0) for e in today_entries) / total
        avg_stress = sum(e.get("stress_level", 0) for e in today_entries if "stress_level" in e) / max(1, total)

        lines.append(f"\n  Average Fatigue: {avg_fatigue:.0f}%")
        lines.append(f"  Average Stress: {avg_stress:.0f}%")

        return "\n".join(lines)

    # ── Suggestions based on state ───────────────────────────
    def get_suggestion(self) -> Optional[str]:
        """Get contextual suggestion based on current state."""
        if self._fatigue_level > 70:
            return "😴 Boss, aap bahut thake lag rahe ho. 10 minute ka break le lo? Chai piyo."
        elif self._fatigue_level > 50:
            return "🥱 Aankhen thodi heavy lag rahi hain. Thoda stretch karo."
        elif self._stress_level > 50:
            return "😰 Stress level high hai. Deep breaths lo. Calming music play karoon?"
        elif self._person_count > 3:
            return f"👥 Room mein {self._person_count} log hain. Group mode activate karoon?"
        return None
