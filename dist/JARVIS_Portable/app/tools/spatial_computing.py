"""
JARVIS GOAT — Phase 9: Spatial Computing
Room mapping, object detection, distance estimation, AR overlays,
object tracking/memory, scene understanding, and real-time OCR.
All powered by webcam + MediaPipe + OpenCV + LLM vision.
"""

import asyncio
import json
import math
import os
import time
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple

from utils.logger import logger

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    import mediapipe as mp
    _test = mp.solutions.pose  # Verify solutions exists
    _MEDIAPIPE = True
except (ImportError, AttributeError):
    _MEDIAPIPE = False

try:
    import numpy as np
    _NUMPY = True
except ImportError:
    _NUMPY = False

DATA_DIR = Path(__file__).parent.parent / "data"
SPATIAL_DIR = DATA_DIR / "spatial"
ROOM_MAP_FILE = SPATIAL_DIR / "room_map.json"
OBJECTS_FILE = SPATIAL_DIR / "seen_objects.json"
SNAPSHOTS_DIR = SPATIAL_DIR / "snapshots"

for d in [SPATIAL_DIR, SNAPSHOTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Approximate focal length for common laptop webcams (pixels) ──
# Used for monocular distance estimation
# f = (known_width_pixels * known_distance) / known_real_width
# For a typical 720p webcam at ~60cm, an average face is ~14cm wide = ~200px
FOCAL_LENGTH = 600  # Approximate, calibrated for 720p webcams
KNOWN_FACE_WIDTH_CM = 14.0  # Average human face width


class SpatialComputing:
    """
    Spatial awareness engine:
    - Object detection & recognition via camera + LLM
    - Monocular distance estimation
    - Room mapping (remember where objects are)
    - AR overlay generation (bounding boxes, labels, distances)
    - Scene understanding & description
    - Object tracking across frames
    - Hand pointing direction estimation
    """

    def __init__(self):
        self._ollama = None
        self._room_map = self._load_room_map()
        self._seen_objects = self._load_objects()
        self._last_scene = {}
        self._ar_active = False
        self._tracking_active = False

        # MediaPipe solutions
        self._face_detection = None
        self._hands = None
        self._pose = None
        self._objectron = None

        if _MEDIAPIPE:
            try:
                self._face_detection = mp.solutions.face_detection.FaceDetection(
                    model_selection=0,  # Short range model (within 2m, works with MP 0.10)
                    min_detection_confidence=0.4,
                )
            except Exception as e:
                logger.warning(f"Face detection init failed: {e}")
                # Fallback: no face detection, use pose-based distance only
                self._face_detection = None

            try:
                self._hands = mp.solutions.hands.Hands(
                    static_image_mode=False,
                    max_num_hands=2,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5,
                )
            except Exception as e:
                logger.warning(f"Hands init failed: {e}")

            try:
                self._pose = mp.solutions.pose.Pose(
                    static_image_mode=False,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5,
                )
            except Exception as e:
                logger.warning(f"Pose init failed: {e}")

        logger.info("Spatial Computing initialized")

    def set_ollama(self, ollama):
        self._ollama = ollama

    # ══════════════════════════════════════════════════════════
    # ── DATA PERSISTENCE ──
    # ══════════════════════════════════════════════════════════
    def _load_room_map(self) -> dict:
        if ROOM_MAP_FILE.exists():
            try:
                with open(ROOM_MAP_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {"rooms": {}, "last_scan": None}

    def _save_room_map(self):
        try:
            with open(ROOM_MAP_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._room_map, f, indent=2, default=str)
        except Exception:
            pass

    def _load_objects(self) -> dict:
        if OBJECTS_FILE.exists():
            try:
                with open(OBJECTS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {"objects": [], "last_updated": None}

    def _save_objects(self):
        try:
            with open(OBJECTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._seen_objects, f, indent=2, default=str)
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    # ── DISTANCE ESTIMATION ──
    # ══════════════════════════════════════════════════════════
    def estimate_face_distance(self, frame) -> Optional[dict]:
        """
        Estimate distance of detected face from camera using
        monocular depth estimation (pinhole camera model).

        Formula: distance = (known_width * focal_length) / pixel_width
        """
        if not _CV2 or not _MEDIAPIPE or frame is None:
            return None

        if not self._face_detection:
            return None

        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._face_detection.process(rgb)

        if not results.detections:
            return None

        distances = []
        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            face_width_px = bbox.width * w

            if face_width_px > 10:
                distance_cm = (KNOWN_FACE_WIDTH_CM * FOCAL_LENGTH) / face_width_px
                distances.append({
                    "distance_cm": round(distance_cm, 1),
                    "distance_m": round(distance_cm / 100, 2),
                    "face_width_px": int(face_width_px),
                    "bbox": {
                        "x": round(bbox.xmin, 3),
                        "y": round(bbox.ymin, 3),
                        "w": round(bbox.width, 3),
                        "h": round(bbox.height, 3),
                    },
                    "confidence": round(detection.score[0], 2),
                })

        return distances[0] if distances else None

    def get_distance_report(self, frame) -> str:
        """Get a human-readable distance report for faces in frame."""
        result = self.estimate_face_distance(frame)

        # Fallback: use body pose (shoulder width) if face detection fails
        if not result:
            body = self.analyze_body_pose(frame)
            if body and body.get("distance_cm"):
                d_cm = body["distance_cm"]
                d_m = round(d_cm / 100, 2)
                if d_cm < 30:
                    proximity = "bahut paas hai! Screen se thoda door ho jao 👀"
                elif d_cm < 60:
                    proximity = "comfortable distance pe ho ✅"
                elif d_cm < 120:
                    proximity = "thoda door ho, normal hai"
                else:
                    proximity = "kaafi door ho camera se"
                return (
                    f"📏 Distance Estimation (body-based):\n"
                    f"  Distance: ~{d_cm} cm ({d_m} m)\n"
                    f"  Method: Shoulder width\n"
                    f"  Status: {proximity}"
                )
            return "Koi face ya body detect nahi hua distance estimate karne ke liye. Camera ke saamne aao."

        d_cm = result["distance_cm"]
        d_m = result["distance_m"]
        conf = result["confidence"]

        if d_cm < 30:
            proximity = "bahut paas hai! Screen se thoda door ho jao 👀"
        elif d_cm < 60:
            proximity = "comfortable distance pe ho ✅"
        elif d_cm < 120:
            proximity = "thoda door ho, normal hai"
        else:
            proximity = "kaafi door ho camera se"

        return (
            f"📏 Distance Estimation:\n"
            f"  Distance: {d_cm} cm ({d_m} m)\n"
            f"  Confidence: {int(conf * 100)}%\n"
            f"  Status: {proximity}"
        )

    # ══════════════════════════════════════════════════════════
    # ── HAND POINTING DETECTION ──
    # ══════════════════════════════════════════════════════════
    def detect_pointing_direction(self, frame) -> Optional[dict]:
        """
        Detect where the user is pointing using hand landmarks.
        Uses index finger tip + wrist to estimate pointing direction.
        """
        if not _MEDIAPIPE or not self._hands or frame is None:
            return None

        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb)

        if not results.multi_hand_landmarks:
            return None

        for hand_landmarks in results.multi_hand_landmarks:
            # Index finger tip (landmark 8) and wrist (landmark 0)
            index_tip = hand_landmarks.landmark[8]
            wrist = hand_landmarks.landmark[0]
            index_mcp = hand_landmarks.landmark[5]

            # Check if index finger is extended (pointing)
            # Index tip should be above (lower y) index MCP
            if index_tip.y < index_mcp.y:
                # Calculate pointing direction
                dx = index_tip.x - wrist.x
                dy = index_tip.y - wrist.y

                angle = math.degrees(math.atan2(-dy, dx))

                # Map to screen regions
                tip_x = int(index_tip.x * w)
                tip_y = int(index_tip.y * h)

                # Determine direction
                if angle > 45 and angle < 135:
                    direction = "up / upar"
                elif angle > -135 and angle < -45:
                    direction = "down / niche"
                elif abs(angle) <= 45:
                    direction = "right / daayen"
                else:
                    direction = "left / baayen"

                return {
                    "pointing": True,
                    "direction": direction,
                    "angle": round(angle, 1),
                    "tip_x": tip_x,
                    "tip_y": tip_y,
                    "screen_region": self._get_screen_region(index_tip.x, index_tip.y),
                }

        return None

    def get_pointing_report(self, frame) -> str:
        """Get where the user is pointing."""
        result = self.detect_pointing_direction(frame)
        if not result:
            return "Pointing detect nahi hua. Index finger se kisi cheez ki taraf point karo."

        return (
            f"👆 Pointing Detected:\n"
            f"  Direction: {result['direction']}\n"
            f"  Angle: {result['angle']}°\n"
            f"  Screen region: {result['screen_region']}\n"
            f"  Tip position: ({result['tip_x']}, {result['tip_y']})"
        )

    def _get_screen_region(self, x_norm: float, y_norm: float) -> str:
        """Map normalized coordinates to screen region name."""
        if y_norm < 0.33:
            row = "top"
        elif y_norm < 0.66:
            row = "center"
        else:
            row = "bottom"

        if x_norm < 0.33:
            col = "left"
        elif x_norm < 0.66:
            col = "center"
        else:
            col = "right"

        return f"{row}-{col}"

    # ══════════════════════════════════════════════════════════
    # ── SCENE UNDERSTANDING (LLM Vision) ──
    # ══════════════════════════════════════════════════════════
    async def analyze_scene(self, frame, query: str = "What objects are in this room?") -> str:
        """
        Analyze the scene via camera using LLM vision model.
        Detects objects, room layout, and spatial relationships.
        """
        if frame is None:
            return "Camera frame nahi mila."

        if not self._ollama:
            return "LLM not available for scene analysis."

        try:
            import base64
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            img_b64 = base64.b64encode(buffer).decode('utf-8')

            vision_prompt = f"""{query}

Also identify:
1. All visible objects and their approximate positions (left, center, right, foreground, background)
2. Approximate distances of objects from camera (near, medium, far)
3. Room type (bedroom, office, living room, etc.)
4. Lighting conditions
5. Any text/signs visible

Format your response clearly with sections."""

            VISION_MODEL = "qwen3-vl:235b-cloud"
            try:
                response = await self._ollama.chat(
                    messages=[{
                        "role": "user",
                        "content": vision_prompt,
                        "images": [img_b64],
                    }],
                    system_prompt="You are a spatial awareness AI. Describe the scene with precise spatial details.",
                    model=VISION_MODEL,
                )
                if response:
                    self._last_scene = {
                        "analysis": response,
                        "timestamp": datetime.now().isoformat(),
                        "query": query,
                    }
                    return f"🏠 Scene Analysis:\n\n{response}"
            except Exception as e:
                logger.warning(f"Vision model error: {e}")

            # Fallback to default model
            response = await self._ollama.chat(
                messages=[{
                    "role": "user",
                    "content": vision_prompt,
                    "images": [img_b64],
                }],
                system_prompt="Describe the scene with spatial details.",
            )
            if response:
                self._last_scene = {
                    "analysis": response,
                    "timestamp": datetime.now().isoformat(),
                }
                return f"🏠 Scene Analysis:\n\n{response}"

            return "Scene analyze nahi ho payi."

        except Exception as e:
            return f"Scene analysis error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── ROOM MAPPING ──
    # ══════════════════════════════════════════════════════════
    async def map_room(self, frame, room_name: str = "default") -> str:
        """
        Map the current room by scanning with camera.
        Uses LLM vision to identify objects and their positions,
        then stores the layout in room_map.json.
        """
        if frame is None:
            return "Camera frame nahi mila."

        # Analyze the scene
        analysis = await self.analyze_scene(
            frame,
            "Describe this room in detail. List every visible object, "
            "its position (left/center/right, near/far), approximate size, "
            "and color. Also identify the room type."
        )

        if "error" in analysis.lower():
            return analysis

        # Save snapshot
        snapshot_path = SNAPSHOTS_DIR / f"room_{room_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(str(snapshot_path), frame)

        # Store room layout
        self._room_map["rooms"][room_name] = {
            "analysis": analysis,
            "scanned_at": datetime.now().isoformat(),
            "snapshot": str(snapshot_path),
        }
        self._room_map["last_scan"] = datetime.now().isoformat()
        self._save_room_map()

        # Also detect faces and estimate distances
        distance = self.estimate_face_distance(frame)
        dist_info = ""
        if distance:
            dist_info = f"\n📏 User distance: {distance['distance_cm']} cm"

        return (
            f"🗺️ Room '{room_name}' mapped!\n"
            f"  Snapshot: {snapshot_path}\n"
            f"{dist_info}\n\n"
            f"{analysis}"
        )

    def get_room_map(self, room_name: str = "") -> str:
        """Show saved room maps."""
        if not self._room_map["rooms"]:
            return "Koi room map nahi hai. 'Room map karo' bolke scan karo."

        if room_name and room_name in self._room_map["rooms"]:
            room = self._room_map["rooms"][room_name]
            return (
                f"🗺️ Room: {room_name}\n"
                f"  Scanned: {room.get('scanned_at', 'unknown')}\n"
                f"  Snapshot: {room.get('snapshot', 'none')}\n\n"
                f"{room.get('analysis', 'No analysis')}"
            )

        lines = ["🗺️ Room Maps:"]
        for name, room in self._room_map["rooms"].items():
            lines.append(
                f"  🏠 {name}: scanned {room.get('scanned_at', '?')[:16]}"
            )
        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── OBJECT MEMORY ──
    # ══════════════════════════════════════════════════════════
    async def remember_object(self, frame, object_name: str,
                               location: str = "") -> str:
        """
        Save an object's location as seen in the camera.
        Used for "Where's my phone?" type queries later.
        """
        if frame is None:
            return "Camera frame nahi mila."

        # Save snapshot of the object
        snapshot_path = SNAPSHOTS_DIR / f"obj_{object_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(str(snapshot_path), frame)

        # Try to get spatial info
        distance = self.estimate_face_distance(frame)
        dist_str = f"{distance['distance_cm']} cm" if distance else "unknown"

        obj_record = {
            "name": object_name.lower(),
            "location": location or "camera view",
            "seen_at": datetime.now().isoformat(),
            "snapshot": str(snapshot_path),
            "distance": dist_str,
        }

        # Update or add object
        self._seen_objects["objects"] = [
            o for o in self._seen_objects["objects"]
            if o["name"] != object_name.lower()
        ]
        self._seen_objects["objects"].append(obj_record)
        self._seen_objects["last_updated"] = datetime.now().isoformat()
        self._save_objects()

        return (
            f"📍 Object remembered!\n"
            f"  Name: {object_name}\n"
            f"  Location: {location or 'camera view'}\n"
            f"  Distance: {dist_str}\n"
            f"  Snapshot: {snapshot_path}"
        )

    def find_object(self, object_name: str) -> str:
        """Find a previously saved object's location."""
        name = object_name.lower().strip()

        for obj in reversed(self._seen_objects.get("objects", [])):
            if name in obj["name"] or obj["name"] in name:
                return (
                    f"📍 '{obj['name']}' last seen:\n"
                    f"  Location: {obj['location']}\n"
                    f"  Distance: {obj.get('distance', '?')}\n"
                    f"  When: {obj['seen_at'][:16]}\n"
                    f"  Snapshot: {obj.get('snapshot', 'none')}"
                )

        return f"'{object_name}' yaad nahi hai. Camera se dikhaao toh remember kar lunga."

    def list_objects(self) -> str:
        """List all remembered objects."""
        objects = self._seen_objects.get("objects", [])
        if not objects:
            return "Koi object remember nahi hai abhi."

        lines = ["📦 Remembered Objects:"]
        for obj in objects[-20:]:
            lines.append(
                f"  📍 {obj['name']}: {obj['location']} "
                f"({obj.get('seen_at', '?')[:10]})"
            )
        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── AR OVERLAY ──
    # ══════════════════════════════════════════════════════════
    def generate_ar_frame(self, frame) -> 'np.ndarray':
        """
        Generate an AR overlay on the camera frame.
        Draws bounding boxes, labels, distance, and hand tracking.
        Returns the annotated frame.
        """
        if not _CV2 or not _NUMPY or frame is None:
            return frame

        overlay = frame.copy()
        h, w = overlay.shape[:2]
        info_lines = []  # Collect info for bottom bar

        # ── Draw face detection + distance ──
        try:
            if self._face_detection:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_results = self._face_detection.process(rgb)

                if face_results and face_results.detections:
                    for detection in face_results.detections:
                        bbox = detection.location_data.relative_bounding_box
                        x1 = max(0, int(bbox.xmin * w))
                        y1 = max(0, int(bbox.ymin * h))
                        bw = int(bbox.width * w)
                        bh = int(bbox.height * h)

                        # Draw thick green face box
                        cv2.rectangle(overlay, (x1, y1), (x1 + bw, y1 + bh),
                                      (0, 255, 0), 3)
                        # Corner brackets for style
                        c = 15
                        for cx, cy in [(x1, y1), (x1+bw, y1), (x1, y1+bh), (x1+bw, y1+bh)]:
                            dx = c if cx == x1 else -c
                            dy = c if cy == y1 else -c
                            cv2.line(overlay, (cx, cy), (cx+dx, cy), (0, 255, 0), 3)
                            cv2.line(overlay, (cx, cy), (cx, cy+dy), (0, 255, 0), 3)

                        # Distance label
                        face_width_px = bbox.width * w
                        if face_width_px > 10:
                            dist_cm = (KNOWN_FACE_WIDTH_CM * FOCAL_LENGTH) / face_width_px
                            label = f"{dist_cm:.0f}cm"
                            cv2.putText(overlay, label, (x1, y1 - 8),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                                        (0, 255, 0), 2)
                            info_lines.append(f"DIST:{dist_cm:.0f}cm")
        except Exception as e:
            logger.debug(f"AR face error: {e}")

        # ── Draw hand landmarks ──
        try:
            if self._hands:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                hand_results = self._hands.process(rgb)

                if hand_results and hand_results.multi_hand_landmarks:
                    for hand_lms in hand_results.multi_hand_landmarks:
                        # Draw connections
                        mp.solutions.drawing_utils.draw_landmarks(
                            overlay, hand_lms,
                            mp.solutions.hands.HAND_CONNECTIONS,
                            mp.solutions.drawing_utils.DrawingSpec(
                                color=(0, 255, 255), thickness=3, circle_radius=3),
                            mp.solutions.drawing_utils.DrawingSpec(
                                color=(255, 0, 255), thickness=3),
                        )

                        # Pointing ray
                        index_tip = hand_lms.landmark[8]
                        wrist = hand_lms.landmark[0]
                        tip_x, tip_y = int(index_tip.x * w), int(index_tip.y * h)
                        wrist_x, wrist_y = int(wrist.x * w), int(wrist.y * h)

                        dx = tip_x - wrist_x
                        dy = tip_y - wrist_y
                        length = math.sqrt(dx * dx + dy * dy)
                        if length > 0:
                            ext_x = int(tip_x + dx * 2)
                            ext_y = int(tip_y + dy * 2)
                            cv2.arrowedLine(overlay, (wrist_x, wrist_y),
                                            (ext_x, ext_y), (0, 255, 255), 3,
                                            tipLength=0.15)
                    info_lines.append("HAND:OK")
        except Exception as e:
            logger.debug(f"AR hand error: {e}")

        # ── Draw grid overlay (brighter, thicker) ──
        try:
            for i in range(1, 3):
                cv2.line(overlay, (w * i // 3, 0), (w * i // 3, h),
                         (80, 80, 80), 1)
                cv2.line(overlay, (0, h * i // 3), (w, h * i // 3),
                         (80, 80, 80), 1)

            # ── Crosshair at center ──
            cx, cy = w // 2, h // 2
            cv2.line(overlay, (cx - 15, cy), (cx + 15, cy), (0, 255, 255), 1)
            cv2.line(overlay, (cx, cy - 15), (cx, cy + 15), (0, 255, 255), 1)
        except Exception:
            pass

        # ── HUD: top bar ──
        try:
            # Semi-transparent top bar
            cv2.rectangle(overlay, (0, 0), (w, 35), (0, 0, 0), -1)
            cv2.putText(overlay, "JARVIS AR", (8, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(overlay, datetime.now().strftime("%H:%M:%S"), (w - 95, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        except Exception:
            pass

        # ── HUD: bottom status bar ──
        try:
            cv2.rectangle(overlay, (0, h - 25), (w, h), (0, 0, 0), -1)
            status = " | ".join(info_lines) if info_lines else "SCANNING..."
            cv2.putText(overlay, status, (8, h - 7),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 200, 255), 1)
        except Exception:
            pass

        # Blend overlay with original (slight transparency)
        alpha = 0.9
        result = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        return result

    def start_ar_mode(self) -> str:
        """Enable AR overlay on camera feed."""
        self._ar_active = True
        return (
            "🎯 AR Mode ACTIVATED!\n"
            "  Camera feed ab AR overlay ke saath dikhega:\n"
            "  - 🟢 Face detection + distance\n"
            "  - 🖐️ Hand tracking + pointing ray\n"
            "  - 📐 Spatial grid overlay\n"
            "  - 📊 Real-time HUD info"
        )

    def stop_ar_mode(self) -> str:
        """Disable AR overlay."""
        self._ar_active = False
        return "🎯 AR Mode deactivated."

    @property
    def is_ar_active(self) -> bool:
        return self._ar_active

    # ══════════════════════════════════════════════════════════
    # ── BODY SPATIAL ANALYSIS ──
    # ══════════════════════════════════════════════════════════
    def analyze_body_pose(self, frame) -> Optional[dict]:
        """
        Analyze body pose and spatial position using MediaPipe Pose.
        Returns body landmarks, position, and spatial info.
        """
        if not _MEDIAPIPE or not self._pose or frame is None:
            return None

        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._pose.process(rgb)

        if not results.pose_landmarks:
            return None

        landmarks = results.pose_landmarks.landmark

        # Key positions
        nose = landmarks[mp.solutions.pose.PoseLandmark.NOSE]
        l_shoulder = landmarks[mp.solutions.pose.PoseLandmark.LEFT_SHOULDER]
        r_shoulder = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_SHOULDER]
        l_wrist = landmarks[mp.solutions.pose.PoseLandmark.LEFT_WRIST]
        r_wrist = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_WRIST]

        # Estimate body position in frame
        center_x = nose.x
        center_y = nose.y

        if center_x < 0.33:
            horizontal = "left"
        elif center_x > 0.66:
            horizontal = "right"
        else:
            horizontal = "center"

        if center_y < 0.33:
            vertical = "top (standing/tall)"
        elif center_y > 0.66:
            vertical = "bottom (sitting low)"
        else:
            vertical = "middle"

        # Shoulder width for distance estimation
        shoulder_width_px = abs(l_shoulder.x - r_shoulder.x) * w
        if shoulder_width_px > 10:
            KNOWN_SHOULDER_CM = 40.0
            distance_cm = (KNOWN_SHOULDER_CM * FOCAL_LENGTH) / shoulder_width_px
        else:
            distance_cm = None

        # Hand positions
        hands_info = []
        if l_wrist.visibility > 0.5:
            hands_info.append(f"Left hand: {self._get_screen_region(l_wrist.x, l_wrist.y)}")
        if r_wrist.visibility > 0.5:
            hands_info.append(f"Right hand: {self._get_screen_region(r_wrist.x, r_wrist.y)}")

        return {
            "position": f"{horizontal}, {vertical}",
            "distance_cm": round(distance_cm, 1) if distance_cm else None,
            "hands": hands_info,
            "landmark_count": len(landmarks),
        }

    def get_body_report(self, frame) -> str:
        """Get human-readable body spatial report."""
        result = self.analyze_body_pose(frame)
        if not result:
            return "Body pose detect nahi hua. Camera ke saamne aao."

        lines = [
            "🧍 Body Spatial Analysis:",
            f"  Position: {result['position']}",
        ]

        if result["distance_cm"]:
            lines.append(f"  Distance: ~{result['distance_cm']} cm")

        if result["hands"]:
            for h in result["hands"]:
                lines.append(f"  🖐️ {h}")

        lines.append(f"  Landmarks detected: {result['landmark_count']}")
        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── REAL-TIME SIGN/TEXT READING ──
    # ══════════════════════════════════════════════════════════
    async def read_text_from_camera(self, frame) -> str:
        """Read any text visible in the camera using OCR + LLM."""
        if frame is None:
            return "Camera frame nahi mila."

        if not self._ollama:
            return "LLM not available."

        try:
            import base64
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            img_b64 = base64.b64encode(buffer).decode('utf-8')

            response = await self._ollama.chat(
                messages=[{
                    "role": "user",
                    "content": "Read ALL text visible in this image. Include signs, labels, screen text, handwriting, anything. Translate non-English text to English.",
                    "images": [img_b64],
                }],
                system_prompt="You are an OCR AI. Extract all visible text from the image accurately.",
            )

            if response:
                return f"📖 Text detected in camera:\n\n{response}"
            return "Koi readable text nahi mila."

        except Exception as e:
            return f"Text reading error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── SNAPSHOT WITH ANALYSIS ──
    # ══════════════════════════════════════════════════════════
    async def spatial_snapshot(self, frame) -> str:
        """Take a full spatial snapshot — distance, pose, scene."""
        if frame is None:
            return "Camera frame nahi mila."

        lines = ["📸 Spatial Snapshot:"]

        # Distance
        dist = self.estimate_face_distance(frame)
        if dist:
            lines.append(f"\n📏 Distance: {dist['distance_cm']} cm ({dist['distance_m']} m)")

        # Pointing
        pointing = self.detect_pointing_direction(frame)
        if pointing:
            lines.append(f"\n👆 Pointing: {pointing['direction']} (region: {pointing['screen_region']})")

        # Body
        body = self.analyze_body_pose(frame)
        if body:
            lines.append(f"\n🧍 Body: {body['position']}")
            if body['distance_cm']:
                lines.append(f"   Body distance: ~{body['distance_cm']} cm")

        # Save snapshot
        path = SNAPSHOTS_DIR / f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(str(path), frame)
        lines.append(f"\n💾 Saved: {path}")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> str:
        """Get spatial computing status."""
        rooms = len(self._room_map.get("rooms", {}))
        objects = len(self._seen_objects.get("objects", []))
        snapshots = len(list(SNAPSHOTS_DIR.glob("*.jpg"))) if SNAPSHOTS_DIR.exists() else 0

        features = []
        if self._face_detection:
            features.append("Face Detection ✅")
        if self._hands:
            features.append("Hand Tracking ✅")
        if self._pose:
            features.append("Body Pose ✅")
        if not features:
            features.append("MediaPipe not available ❌")

        return (
            f"🌟 Spatial Computing Status:\n"
            f"  AR Mode: {'ON 🟢' if self._ar_active else 'OFF ⚪'}\n"
            f"  Room maps: {rooms}\n"
            f"  Remembered objects: {objects}\n"
            f"  Snapshots: {snapshots}\n"
            f"  Capabilities: {', '.join(features)}\n"
            f"  Last scan: {self._room_map.get('last_scan', 'Never')}"
        )
