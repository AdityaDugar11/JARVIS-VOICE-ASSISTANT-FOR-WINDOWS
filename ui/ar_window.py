"""
JARVIS GOAT — AR Fullscreen Window
Opens a separate OpenCV window with full AR overlays.
Press ESC to close.
"""

import cv2
import threading
import time
import math
import sys
import os
from datetime import datetime

# Ensure project root is on path when run directly
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from utils.logger import logger

try:
    import mediapipe as mp
    _test = mp.solutions.pose
    _MP = True
except (ImportError, AttributeError):
    _MP = False

try:
    import numpy as np
    _NP = True
except ImportError:
    _NP = False


# Known constants for distance estimation
KNOWN_FACE_WIDTH_CM = 14.0
FOCAL_LENGTH = 615.0


class ARWindow:
    """Fullscreen AR overlay window using OpenCV."""

    def __init__(self, spatial_engine=None):
        self.spatial = spatial_engine
        self._running = False
        self._thread = None
        self._cap = None
        self._fps = 0
        self._frame_count = 0
        self._fps_time = time.time()

        # MediaPipe models
        self._face_detection = None
        self._hands = None
        self._pose = None

        if _MP:
            try:
                self._face_detection = mp.solutions.face_detection.FaceDetection(
                    model_selection=0, min_detection_confidence=0.4)
            except Exception:
                pass
            try:
                self._hands = mp.solutions.hands.Hands(
                    max_num_hands=2, min_detection_confidence=0.5,
                    min_tracking_confidence=0.4)
            except Exception:
                pass
            try:
                self._pose = mp.solutions.pose.Pose(
                    min_detection_confidence=0.5, min_tracking_confidence=0.4)
            except Exception:
                pass

    def start(self) -> str:
        """Start the AR window in a background thread."""
        if self._running:
            return "AR Window already open, Boss!"

        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("AR Fullscreen Window started")
        return "🕶️ AR Window open ho gaya! ESC dabao band karne ke liye."

    def stop(self):
        """Stop the AR window."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)
            self._thread = None
        logger.info("AR Window stopped")

    @property
    def is_running(self):
        return self._running

    def _run_loop(self):
        """Main AR rendering loop — runs in background thread."""
        try:
            self._cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self._cap.isOpened():
                self._cap = cv2.VideoCapture(0)
            if not self._cap.isOpened():
                logger.error("AR Window: Camera not available")
                self._running = False
                return

            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self._cap.set(cv2.CAP_PROP_FPS, 30)

            cv2.namedWindow("JARVIS AR", cv2.WINDOW_NORMAL)
            cv2.setWindowProperty("JARVIS AR", cv2.WND_PROP_FULLSCREEN,
                                  cv2.WINDOW_FULLSCREEN)

            while self._running:
                ret, frame = self._cap.read()
                if not ret:
                    time.sleep(0.01)
                    continue

                # Calculate FPS
                self._frame_count += 1
                elapsed = time.time() - self._fps_time
                if elapsed >= 1.0:
                    self._fps = self._frame_count / elapsed
                    self._frame_count = 0
                    self._fps_time = time.time()

                # Generate AR overlay
                ar_frame = self._render_ar(frame)

                cv2.imshow("JARVIS AR", ar_frame)

                # ESC key to close
                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC
                    break

        except Exception as e:
            logger.error(f"AR Window error: {e}")
        finally:
            self._running = False
            if self._cap:
                self._cap.release()
                self._cap = None
            try:
                cv2.destroyWindow("JARVIS AR")
            except Exception:
                pass

    def _render_ar(self, frame):
        """Render full AR overlay on frame."""
        if not _NP:
            return frame

        overlay = frame.copy()
        h, w = overlay.shape[:2]
        info_lines = []
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # ═══════════ FACE DETECTION + DISTANCE ═══════════
        face_count = 0
        try:
            if self._face_detection:
                face_results = self._face_detection.process(rgb)
                if face_results and face_results.detections:
                    face_count = len(face_results.detections)
                    for det in face_results.detections:
                        bbox = det.location_data.relative_bounding_box
                        x1 = max(0, int(bbox.xmin * w))
                        y1 = max(0, int(bbox.ymin * h))
                        bw = int(bbox.width * w)
                        bh = int(bbox.height * h)

                        # Sci-fi face box with corners
                        cv2.rectangle(overlay, (x1, y1), (x1+bw, y1+bh),
                                      (0, 255, 0), 2)
                        c = 20
                        corners = [(x1, y1), (x1+bw, y1), (x1, y1+bh), (x1+bw, y1+bh)]
                        for cx, cy in corners:
                            dx = c if cx == x1 else -c
                            dy = c if cy == y1 else -c
                            cv2.line(overlay, (cx, cy), (cx+dx, cy), (0, 255, 0), 3)
                            cv2.line(overlay, (cx, cy), (cx, cy+dy), (0, 255, 0), 3)

                        # Distance
                        face_w_px = bbox.width * w
                        if face_w_px > 10:
                            dist_cm = (KNOWN_FACE_WIDTH_CM * FOCAL_LENGTH) / face_w_px
                            dist_label = f"{dist_cm:.0f}cm ({dist_cm/100:.1f}m)"
                            cv2.putText(overlay, dist_label, (x1, y1 - 12),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                                        (0, 255, 0), 2)
                            info_lines.append(f"DIST: {dist_cm:.0f}cm")

                        # Confidence
                        conf = f"{det.score[0]:.0%}"
                        cv2.putText(overlay, conf, (x1 + bw - 55, y1 - 12),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                                    (0, 200, 255), 2)

                        # "IDENTIFIED" label
                        cv2.putText(overlay, "IDENTIFIED", (x1, y1 + bh + 20),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                                    (0, 255, 0), 1)
        except Exception:
            pass

        # ═══════════ HAND TRACKING ═══════════
        try:
            if self._hands:
                hand_results = self._hands.process(rgb)
                if hand_results and hand_results.multi_hand_landmarks:
                    for i, hand_lms in enumerate(hand_results.multi_hand_landmarks):
                        mp.solutions.drawing_utils.draw_landmarks(
                            overlay, hand_lms,
                            mp.solutions.hands.HAND_CONNECTIONS,
                            mp.solutions.drawing_utils.DrawingSpec(
                                color=(0, 255, 255), thickness=2, circle_radius=3),
                            mp.solutions.drawing_utils.DrawingSpec(
                                color=(255, 0, 255), thickness=2),
                        )

                        # Pointing ray
                        tip = hand_lms.landmark[8]
                        wrist = hand_lms.landmark[0]
                        tx, ty = int(tip.x * w), int(tip.y * h)
                        wx, wy = int(wrist.x * w), int(wrist.y * h)
                        dx, dy = tx - wx, ty - wy
                        length = math.sqrt(dx*dx + dy*dy)
                        if length > 0:
                            ex = int(tx + dx * 3)
                            ey = int(ty + dy * 3)
                            cv2.arrowedLine(overlay, (wx, wy), (ex, ey),
                                            (0, 255, 255), 2, tipLength=0.08)

                        # Hand label
                        handedness = "R" if hand_results.multi_handedness[i].classification[0].label == "Right" else "L"
                        cv2.putText(overlay, f"HAND-{handedness}", (wx - 20, wy - 15),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

                    info_lines.append(f"HANDS: {len(hand_results.multi_hand_landmarks)}")
        except Exception:
            pass

        # ═══════════ BODY POSE ═══════════
        try:
            if self._pose:
                pose_results = self._pose.process(rgb)
                if pose_results and pose_results.pose_landmarks:
                    mp.solutions.drawing_utils.draw_landmarks(
                        overlay, pose_results.pose_landmarks,
                        mp.solutions.pose.POSE_CONNECTIONS,
                        mp.solutions.drawing_utils.DrawingSpec(
                            color=(255, 100, 0), thickness=2, circle_radius=2),
                        mp.solutions.drawing_utils.DrawingSpec(
                            color=(0, 100, 255), thickness=2),
                    )
                    info_lines.append("POSE: OK")

                    # Shoulder-based distance
                    lms = pose_results.pose_landmarks.landmark
                    ls = lms[mp.solutions.pose.PoseLandmark.LEFT_SHOULDER]
                    rs = lms[mp.solutions.pose.PoseLandmark.RIGHT_SHOULDER]
                    if ls.visibility > 0.5 and rs.visibility > 0.5:
                        sw_px = abs(ls.x - rs.x) * w
                        if sw_px > 10:
                            shoulder_w_cm = 40.0
                            body_dist = (shoulder_w_cm * FOCAL_LENGTH) / sw_px
                            if not any("DIST" in l for l in info_lines):
                                info_lines.append(f"BODY-DIST: {body_dist:.0f}cm")
        except Exception:
            pass

        # ═══════════ GRID OVERLAY ═══════════
        try:
            for i in range(1, 3):
                cv2.line(overlay, (w*i//3, 0), (w*i//3, h), (60, 60, 60), 1)
                cv2.line(overlay, (0, h*i//3), (w, h*i//3), (60, 60, 60), 1)

            # Center crosshair
            cx, cy = w//2, h//2
            cv2.line(overlay, (cx-25, cy), (cx+25, cy), (0, 255, 255), 1)
            cv2.line(overlay, (cx, cy-25), (cx, cy+25), (0, 255, 255), 1)
            cv2.circle(overlay, (cx, cy), 5, (0, 255, 255), 1)

            # Corner markers
            m = 40
            for px, py in [(0, 0), (w, 0), (0, h), (w, h)]:
                dx = m if px == 0 else -m
                dy = m if py == 0 else -m
                cv2.line(overlay, (px, py), (px+dx, py), (0, 200, 255), 2)
                cv2.line(overlay, (px, py), (px, py+dy), (0, 200, 255), 2)
        except Exception:
            pass

        # ═══════════ HUD: TOP BAR ═══════════
        try:
            cv2.rectangle(overlay, (0, 0), (w, 45), (0, 0, 0), -1)
            cv2.putText(overlay, "JARVIS AR MODE", (15, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
            time_str = datetime.now().strftime("%H:%M:%S")
            cv2.putText(overlay, time_str, (w - 145, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            # FPS
            cv2.putText(overlay, f"{self._fps:.0f} FPS", (w//2 - 40, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        except Exception:
            pass

        # ═══════════ HUD: BOTTOM BAR ═══════════
        try:
            cv2.rectangle(overlay, (0, h-35), (w, h), (0, 0, 0), -1)
            status = " | ".join(info_lines) if info_lines else "SCANNING..."
            cv2.putText(overlay, status, (15, h - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 200, 255), 1)

            # Face count on right
            face_text = f"FACES: {face_count}"
            cv2.putText(overlay, face_text, (w - 150, h - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1)
        except Exception:
            pass

        # ═══════════ HUD: SIDE INDICATORS ═══════════
        try:
            # Left side - scan lines effect
            for y in range(50, h - 40, 8):
                alpha_val = 0.3 + 0.2 * math.sin(y * 0.05 + time.time() * 3)
                length = int(15 * alpha_val)
                cv2.line(overlay, (0, y), (length, y), (0, 100, 0), 1)
                cv2.line(overlay, (w, y), (w - length, y), (0, 100, 0), 1)
        except Exception:
            pass

        # Blend
        alpha = 0.92
        result = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        # ESC instruction
        cv2.putText(result, "Press ESC to exit", (w//2 - 80, h - 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

        return result

    def __del__(self):
        self.stop()
