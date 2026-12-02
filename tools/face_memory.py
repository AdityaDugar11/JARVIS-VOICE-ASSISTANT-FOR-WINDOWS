"""
JARVIS GOAT — Face Memory System
Remembers faces by associating face encodings with names.
Uses OpenCV for face detection and stores face data persistently.

Features:
  - Learn a new face: "I am Aditya Dugar" → saves face encoding with name
  - Recognize known faces from camera feed
  - Remember relationships (e.g., "This is my friend Yashas")
  - Persistent storage in JSON + face image crops
"""

import asyncio
import os
import json
import time
import hashlib
import base64
from typing import Optional, Dict, List, Tuple
from datetime import datetime

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import cv2
    import numpy as np
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    from PIL import Image
    _PIL = True
except ImportError:
    _PIL = False


# ── Storage paths ────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACE_DB_DIR = os.path.join(PROJECT_ROOT, "data", "faces")
FACE_DB_FILE = os.path.join(FACE_DB_DIR, "face_memory.json")
FACE_IMAGES_DIR = os.path.join(FACE_DB_DIR, "images")


class FaceMemory:
    """
    Persistent face memory system.
    Stores face histogram signatures + crops for recognition.
    Uses OpenCV Haar cascades for detection and histogram comparison.
    """

    def __init__(self):
        os.makedirs(FACE_IMAGES_DIR, exist_ok=True)
        self._face_cascade = None
        self._db: Dict[str, dict] = {}  # name → face data

        if _CV2:
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self._face_cascade = cv2.CascadeClassifier(cascade_path)

        self._load_db()

    # ── Database ─────────────────────────────────────────────
    def _load_db(self):
        """Load face memory from disk."""
        try:
            if os.path.exists(FACE_DB_FILE):
                with open(FACE_DB_FILE, 'r', encoding='utf-8') as f:
                    self._db = json.load(f)
                logger.info(f"Face memory loaded: {len(self._db)} known faces")
        except Exception as e:
            logger.error(f"Face memory load error: {e}")
            self._db = {}

    def _save_db(self):
        """Save face memory to disk."""
        try:
            with open(FACE_DB_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._db, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Face memory save error: {e}")

    # ── Face Detection ───────────────────────────────────────
    def _detect_faces(self, frame) -> list:
        """Detect faces in a frame, return list of (x, y, w, h)."""
        if self._face_cascade is None:
            return []
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self._face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
        )
        return list(faces)

    def _extract_face_crop(self, frame, face_rect) -> np.ndarray:
        """Extract and resize face region."""
        x, y, w, h = face_rect
        # Add some padding
        pad = int(w * 0.15)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(frame.shape[1], x + w + pad)
        y2 = min(frame.shape[0], y + h + pad)
        crop = frame[y1:y2, x1:x2]
        # Resize to standard size for comparison
        return cv2.resize(crop, (128, 128))

    def _compute_histogram(self, face_crop) -> list:
        """Compute a color histogram signature for a face."""
        hsv = cv2.cvtColor(face_crop, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
        cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
        return hist.flatten().tolist()

    def _compute_gray_histogram(self, face_crop) -> list:
        """Compute grayscale structural histogram (more robust to lighting)."""
        gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)  # Normalize lighting
        hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
        cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
        return hist.flatten().tolist()

    def _compare_histograms(self, hist1: list, hist2: list) -> float:
        """Compare two face histograms. Returns similarity 0-1."""
        h1 = np.array(hist1, dtype=np.float32)
        h2 = np.array(hist2, dtype=np.float32)
        return cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL)

    def _compare_face(self, current_crop, person: dict) -> float:
        """Compare a face crop against a person's stored samples.
        Uses multi-sample matching: checks ALL stored histograms.
        Returns best score (0-1)."""
        current_hsv = self._compute_histogram(current_crop)
        current_gray = self._compute_gray_histogram(current_crop)

        best_score = 0.0

        # Check against all stored samples (multi-angle)
        samples = person.get("samples", [])
        if not samples and "histogram" in person:
            # Legacy: single histogram
            samples = [{"hsv": person["histogram"]}]

        for sample in samples:
            hsv_hist = sample.get("hsv", [])
            gray_hist = sample.get("gray", [])

            hsv_score = 0.0
            gray_score = 0.0

            if hsv_hist:
                hsv_score = self._compare_histograms(current_hsv, hsv_hist)
            if gray_hist:
                gray_score = self._compare_histograms(current_gray, gray_hist)

            # Combined score: gray is more robust, weight it higher
            if gray_hist:
                combined = hsv_score * 0.4 + gray_score * 0.6
            else:
                combined = hsv_score

            best_score = max(best_score, combined)

        # Also check legacy single histogram
        if "histogram" in person and not samples:
            legacy_score = self._compare_histograms(current_hsv, person["histogram"])
            best_score = max(best_score, legacy_score)

        return best_score

    # ── Learn Face ───────────────────────────────────────────
    @handle_errors(user_message="Face learn karne mein problem, Boss.")
    async def learn_face(self, name: str, relationship: str = "",
                          frame=None, dashboard=None) -> str:
        """
        Learn a new face from the camera.
        Saves MULTIPLE face samples (histograms + crops) for robust matching.
        """
        if not _CV2:
            return "OpenCV install karo: pip install opencv-python"

        # Get frame from dashboard camera or capture new
        if frame is None and dashboard and dashboard._camera_active:
            frame = dashboard._latest_frame
        
        if frame is None:
            # Try capturing directly
            frame = await asyncio.get_event_loop().run_in_executor(
                None, self._capture_frame
            )

        if frame is None:
            return "Camera se frame nahi mila. Camera on karo pehle."

        # Detect faces
        faces = self._detect_faces(frame)
        if not faces:
            return "Face detect nahi hua. Camera ke saamne aao aur try karo."

        # Use the largest face (closest to camera)
        largest = max(faces, key=lambda f: f[2] * f[3])
        face_crop = self._extract_face_crop(frame, largest)
        hsv_hist = self._compute_histogram(face_crop)
        gray_hist = self._compute_gray_histogram(face_crop)

        # Save face image
        face_id = hashlib.md5(name.lower().encode()).hexdigest()[:8]
        ts = datetime.now().strftime('%H%M%S')
        img_path = os.path.join(FACE_IMAGES_DIR, f"{face_id}_{name.replace(' ', '_')}_{ts}.jpg")
        cv2.imwrite(img_path, face_crop)

        key = name.lower()
        new_sample = {"hsv": hsv_hist, "gray": gray_hist, "image": img_path}

        if key in self._db:
            # Add as additional sample (multi-angle training)
            if "samples" not in self._db[key]:
                # Migrate legacy single histogram
                old_hist = self._db[key].get("histogram", [])
                old_img = self._db[key].get("image_path", "")
                self._db[key]["samples"] = []
                if old_hist:
                    self._db[key]["samples"].append({"hsv": old_hist, "gray": [], "image": old_img})
            self._db[key]["samples"].append(new_sample)
            self._db[key]["last_seen"] = datetime.now().isoformat()
            sample_count = len(self._db[key]["samples"])
            self._save_db()
            logger.info(f"Face sample #{sample_count} added for {name}")
            return f"{name} ka naya angle yaad kar liya! Total {sample_count} samples hain ab. Recognition aur strong hogi."
        else:
            # New person
            self._db[key] = {
                "name": name,
                "relationship": relationship,
                "histogram": hsv_hist,
                "samples": [new_sample],
                "image_path": img_path,
                "learned_at": datetime.now().isoformat(),
                "last_seen": datetime.now().isoformat(),
                "times_seen": 1,
                "details": {},
            }
            self._save_db()
            rel_text = f" ({relationship})" if relationship else ""
            logger.info(f"Face learned: {name}{rel_text}")
            return f"{name} ka face yaad kar liya, Boss!{rel_text} Ab main inhe pehchaan lunga."

    # ── Recognize Face ───────────────────────────────────────
    @handle_errors(user_message="Face recognition mein problem, Boss.")
    async def recognize_face(self, frame=None, dashboard=None) -> Optional[dict]:
        """
        Recognize a face from the camera using multi-sample matching.
        Returns the matching person's data or None.
        """
        if not _CV2 or not self._db:
            return None

        if frame is None and dashboard and dashboard._camera_active:
            frame = dashboard._latest_frame

        if frame is None:
            return None

        faces = self._detect_faces(frame)
        if not faces:
            return None

        largest = max(faces, key=lambda f: f[2] * f[3])
        face_crop = self._extract_face_crop(frame, largest)

        # Compare against all known faces using multi-sample matching
        best_match = None
        best_score = 0.0
        THRESHOLD = 0.50  # Lowered: multi-sample + gray hist compensates

        for key, person in self._db.items():
            score = self._compare_face(face_crop, person)
            logger.debug(f"Face compare '{person.get('name','?')}': score={score:.3f}")
            if score > THRESHOLD and score > best_score:
                best_score = score
                best_match = person

        if best_match:
            # Update last seen
            best_match["last_seen"] = datetime.now().isoformat()
            best_match["times_seen"] = best_match.get("times_seen", 0) + 1
            self._save_db()
            logger.info(f"Face recognized: {best_match['name']} (score: {best_score:.2f})")
        else:
            logger.info(f"Face NOT matched. Best score was {best_score:.3f} (threshold: {THRESHOLD})")

        return best_match

    # ── Who Is This ──────────────────────────────────────────
    @handle_errors(user_message="Face check karne mein problem, Boss.")
    async def who_is_this(self, frame=None, dashboard=None) -> str:
        """Identify who is in front of the camera."""
        person = await self.recognize_face(frame=frame, dashboard=dashboard)
        if person:
            name = person["name"]
            rel = person.get("relationship", "")
            times = person.get("times_seen", 1)
            rel_text = f" Ye aapke {rel} hain." if rel else ""
            return f"Ye {name} hain!{rel_text} Main inhe {times} baar dekh chuka hoon."
        else:
            return ("Ye chehra pehchaan nahi aa raha. Agar aap chahte ho ki main yaad "
                    "rakhoon toh bolna 'Ye [naam] hai' ya 'I am [naam]'.")

    # ── Update Person Details ────────────────────────────────
    async def update_person_details(self, name: str, details: dict) -> str:
        """Update details about a person (clothing, features, etc.)."""
        key = name.lower()
        if key in self._db:
            if "details" not in self._db[key]:
                self._db[key]["details"] = {}
            self._db[key]["details"].update(details)
            self._db[key]["details"]["last_updated"] = datetime.now().isoformat()
            self._save_db()
            return f"{name} ki details update kar di, Boss."
        return f"{name} face memory mein nahi hai. Pehle unka face learn karo."

    # ── List Known Faces ─────────────────────────────────────
    async def list_known_faces(self) -> str:
        """List all remembered faces."""
        if not self._db:
            return "Abhi tak kisi ka face yaad nahi kiya, Boss."

        lines = ["📋 Known Faces:"]
        for key, person in self._db.items():
            name = person["name"]
            rel = person.get("relationship", "")
            times = person.get("times_seen", 0)
            last = person.get("last_seen", "unknown")
            rel_text = f" ({rel})" if rel else ""
            lines.append(f"  • {name}{rel_text} — {times}x seen, last: {last[:10]}")

        return "\n".join(lines)

    # ── Helper ───────────────────────────────────────────────
    def _capture_frame(self):
        """Capture a single frame from camera (blocking)."""
        try:
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return None
            time.sleep(0.3)
            for _ in range(5):
                ret, frame = cap.read()
            cap.release()
            if ret:
                return frame
            return None
        except Exception:
            return None

    # ── Train From Image Files ───────────────────────────────
    def train_from_images(self, name: str, image_paths: list,
                           relationship: str = "") -> str:
        """Train face recognition from multiple image files.
        Used to add multiple angles for robust recognition."""
        if not _CV2:
            return "OpenCV not available."

        added = 0
        key = name.lower()

        if key not in self._db:
            self._db[key] = {
                "name": name,
                "relationship": relationship,
                "histogram": [],
                "samples": [],
                "image_path": "",
                "learned_at": datetime.now().isoformat(),
                "last_seen": datetime.now().isoformat(),
                "times_seen": 0,
                "details": {},
            }

        if "samples" not in self._db[key]:
            self._db[key]["samples"] = []

        for img_path in image_paths:
            try:
                frame = cv2.imread(img_path)
                if frame is None:
                    continue

                faces = self._detect_faces(frame)
                if not faces:
                    # Try with lower constraints
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = self._face_cascade.detectMultiScale(
                        gray, scaleFactor=1.05, minNeighbors=3, minSize=(50, 50)
                    )
                    faces = list(faces)
                if not faces:
                    logger.warning(f"No face in {img_path}")
                    continue

                largest = max(faces, key=lambda f: f[2] * f[3])
                face_crop = self._extract_face_crop(frame, largest)
                hsv_hist = self._compute_histogram(face_crop)
                gray_hist = self._compute_gray_histogram(face_crop)

                # Save crop
                crop_name = f"{key}_train_{added}.jpg"
                crop_path = os.path.join(FACE_IMAGES_DIR, crop_name)
                cv2.imwrite(crop_path, face_crop)

                self._db[key]["samples"].append({
                    "hsv": hsv_hist,
                    "gray": gray_hist,
                    "image": crop_path,
                })
                added += 1
                logger.info(f"Trained face sample from {img_path}")

            except Exception as e:
                logger.error(f"Train error for {img_path}: {e}")

        if added > 0:
            if not self._db[key]["histogram"] and self._db[key]["samples"]:
                self._db[key]["histogram"] = self._db[key]["samples"][0].get("hsv", [])
            self._save_db()

        total = len(self._db[key].get("samples", []))
        return f"{name}: {added} new samples trained! Total {total} samples now."

    # ── Forget Face ──────────────────────────────────────────
    async def forget_face(self, name: str) -> str:
        """Remove a face from memory."""
        key = name.lower()
        if key in self._db:
            # Delete all sample images
            for sample in self._db[key].get("samples", []):
                img = sample.get("image", "")
                if img and os.path.exists(img):
                    try:
                        os.remove(img)
                    except Exception:
                        pass
            img_path = self._db[key].get("image_path", "")
            if img_path and os.path.exists(img_path):
                try:
                    os.remove(img_path)
                except Exception:
                    pass
            del self._db[key]
            self._save_db()
            return f"{name} ko memory se hata diya, Boss."
        return f"{name} memory mein tha hi nahi, Boss."
