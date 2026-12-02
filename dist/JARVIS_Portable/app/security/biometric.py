"""
JARVIS GOAT — Phase 2: Biometric Security System
Face unlock + 6-digit PIN + intruder detection + auto-lock.

Features:
  - Face unlock using FaceMemory (owner recognition)
  - 6-digit PIN (hashed + stored in config/security.json)
  - Intruder detection: 3 wrong PINs → camera capture + screenshot + alerts
  - Auto-lock after 5 minutes of no owner face
  - First-time setup wizard
  - GPS tracking via IP geolocation
"""

import os
import json
import hashlib
import time
import asyncio
from datetime import datetime
from typing import Optional, Callable, Awaitable

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

# ── Paths ────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECURITY_FILE = os.path.join(PROJECT_ROOT, "config", "security.json")
INTRUDER_DIR = os.path.join(PROJECT_ROOT, "data", "security", "intruders")


def _hash_pin(pin: str) -> str:
    """Hash a PIN with salt for secure storage."""
    salt = "JARVIS_GOAT_BIOMETRIC_2026"
    return hashlib.sha256(f"{salt}:{pin}".encode()).hexdigest()


class BiometricSecurity:
    """
    JARVIS Biometric Security System.
    Face unlock + 6-digit PIN + intruder detection.
    """

    def __init__(self, face_memory=None, telegram_bot=None):
        self.face_memory = face_memory
        self.telegram_bot = telegram_bot

        # State
        self.is_locked = True
        self.is_setup_complete = False
        self.owner_name = ""
        self.wrong_pin_count = 0
        self.max_wrong_attempts = 3
        self.auto_lock_timeout = 3600  # 1 hour in seconds
        self._last_owner_seen = time.time()
        self._auto_lock_running = False

        # Callbacks
        self._on_lock_change: Optional[Callable] = None
        self._on_intruder: Optional[Callable] = None

        # Load config
        os.makedirs(os.path.dirname(SECURITY_FILE), exist_ok=True)
        os.makedirs(INTRUDER_DIR, exist_ok=True)
        self._config = self._load_config()
        self.is_setup_complete = self._config.get("setup_complete", False)
        self.owner_name = self._config.get("owner_name", "")

    # ── Config Persistence ───────────────────────────────────
    def _load_config(self) -> dict:
        """Load security config."""
        try:
            if os.path.exists(SECURITY_FILE):
                with open(SECURITY_FILE, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Security config load error: {e}")
        return {}

    def _save_config(self):
        """Save security config."""
        try:
            os.makedirs(os.path.dirname(SECURITY_FILE), exist_ok=True)
            with open(SECURITY_FILE, 'w') as f:
                json.dump(self._config, f, indent=2)
        except Exception as e:
            logger.error(f"Security config save error: {e}")

    # ── First-Time Setup ─────────────────────────────────────
    async def setup(self, pin: str, owner_name: str = "Aditya Dugar",
                     dashboard=None) -> str:
        """
        First-time security setup.
        Sets PIN and learns owner's face.
        """
        if len(pin) != 6 or not pin.isdigit():
            return "PIN 6 digit ka hona chahiye, Boss. Sirf numbers."

        # Hash and store PIN
        self._config["pin_hash"] = _hash_pin(pin)
        self._config["owner_name"] = owner_name
        self._config["setup_complete"] = True
        self._config["setup_date"] = datetime.now().isoformat()
        self._config["auto_lock_timeout"] = self.auto_lock_timeout

        self.owner_name = owner_name
        self.is_setup_complete = True
        self._save_config()

        # Learn owner's face — pass frame directly
        face_result = ""
        if self.face_memory:
            frame = None
            if dashboard and hasattr(dashboard, '_latest_frame') and dashboard._latest_frame is not None:
                frame = dashboard._latest_frame.copy()
            face_result = await self.face_memory.learn_face(
                name=owner_name,
                relationship="owner",
                frame=frame,
                dashboard=dashboard,
            )

        logger.info(f"Security setup complete for {owner_name}")
        return f"Security setup ho gaya, Boss! PIN set ho gaya aur face yaad kar liya. {face_result}"

    # ── PIN Verification ─────────────────────────────────────
    def verify_pin(self, pin: str) -> bool:
        """Verify a PIN against stored hash."""
        stored_hash = self._config.get("pin_hash", "")
        if not stored_hash:
            return False
        return _hash_pin(pin) == stored_hash

    async def attempt_pin_unlock(self, pin: str, dashboard=None) -> dict:
        """
        Attempt to unlock with PIN.
        Returns: {"success": bool, "message": str, "intruder": bool}
        """
        if self.verify_pin(pin):
            self.wrong_pin_count = 0
            self.is_locked = False
            self._last_owner_seen = time.time()
            logger.info("PIN unlock successful")
            if self._on_lock_change:
                self._on_lock_change(False)
            return {
                "success": True,
                "message": "PIN correct! Welcome back, Boss!",
                "intruder": False,
            }

        # Wrong PIN
        self.wrong_pin_count += 1
        remaining = self.max_wrong_attempts - self.wrong_pin_count
        logger.warning(f"Wrong PIN attempt #{self.wrong_pin_count}")

        if self.wrong_pin_count >= self.max_wrong_attempts:
            # INTRUDER DETECTED!
            logger.warning("INTRUDER DETECTED! 3 wrong PIN attempts!")
            intruder_info = await self._capture_intruder(dashboard)
            self.wrong_pin_count = 0  # Reset counter

            return {
                "success": False,
                "message": "⚠️ SECURITY ALERT! Intruder detected! Photo captured.",
                "intruder": True,
                "intruder_info": intruder_info,
            }

        return {
            "success": False,
            "message": f"Wrong PIN! {remaining} attempts remaining.",
            "intruder": False,
        }

    # ── Face Unlock ──────────────────────────────────────────
    async def attempt_face_unlock(self, frame=None, dashboard=None) -> dict:
        """
        Attempt to unlock with face recognition.
        Pass frame directly for lock-screen usage.
        Returns: {"success": bool, "message": str, "person": str}
        """
        if not self.face_memory:
            return {"success": False, "message": "Face memory not available.", "person": ""}

        # Get frame from parameter, dashboard lock cam, or main cam
        if frame is None and dashboard:
            if hasattr(dashboard, '_latest_frame') and dashboard._latest_frame is not None:
                frame = dashboard._latest_frame.copy()

        if frame is None:
            return {"success": False, "message": "Camera frame not available.", "person": ""}

        # Pass frame directly to recognize_face
        person = await self.face_memory.recognize_face(frame=frame)

        if person and person.get("relationship") == "owner":
            self.is_locked = False
            self.wrong_pin_count = 0
            self._last_owner_seen = time.time()
            name = person.get("name", "Boss")
            logger.info(f"Face unlock successful: {name}")
            if self._on_lock_change:
                self._on_lock_change(False)
            return {
                "success": True,
                "message": f"Welcome back, {name}! Face recognized.",
                "person": name,
            }

        if person:
            name = person.get("name", "Unknown")
            return {
                "success": False,
                "message": f"{name} detected, but not the owner. PIN se unlock karo.",
                "person": name,
            }

        return {
            "success": False,
            "message": "Face not recognized. PIN use karo.",
            "person": "",
        }

    # ── Lock ─────────────────────────────────────────────────
    def lock(self):
        """Lock JARVIS."""
        self.is_locked = True
        self.wrong_pin_count = 0
        logger.info("JARVIS locked")
        if self._on_lock_change:
            self._on_lock_change(True)

    def unlock(self):
        """Force unlock (e.g., after face match)."""
        self.is_locked = False
        self.wrong_pin_count = 0
        self._last_owner_seen = time.time()
        logger.info("JARVIS unlocked")
        if self._on_lock_change:
            self._on_lock_change(False)

    # ── Auto-Lock ────────────────────────────────────────────
    def owner_seen(self):
        """Call this whenever owner's face is detected."""
        self._last_owner_seen = time.time()

    def check_auto_lock(self) -> bool:
        """Check if auto-lock should trigger. Returns True if locked."""
        if self.is_locked:
            return True
        elapsed = time.time() - self._last_owner_seen
        if elapsed > self.auto_lock_timeout:
            logger.info(f"Auto-lock triggered: {elapsed:.0f}s since owner last seen")
            self.lock()
            return True
        return False

    # ── Intruder Detection ───────────────────────────────────
    async def _capture_intruder(self, dashboard=None) -> dict:
        """
        Capture intruder photo + screenshot after 3 wrong PINs.
        Sends alert via Telegram + Email.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        info = {"timestamp": timestamp, "camera_photo": None, "screenshot": None}

        # 1. Capture camera photo
        if _CV2:
            try:
                frame = None
                # Try getting from dashboard latest frame (lock camera)
                if dashboard and hasattr(dashboard, '_latest_frame') and dashboard._latest_frame is not None:
                    frame = dashboard._latest_frame.copy()
                else:
                    # Try capturing directly
                    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                    if not cap.isOpened():
                        cap = cv2.VideoCapture(0)
                    if cap.isOpened():
                        time.sleep(0.5)
                        for _ in range(8):
                            ret, frame = cap.read()
                        cap.release()

                if frame is not None:
                    photo_path = os.path.join(INTRUDER_DIR, f"intruder_{timestamp}.jpg")
                    cv2.imwrite(photo_path, frame)
                    info["camera_photo"] = photo_path
                    logger.info(f"Intruder photo saved: {photo_path}")
            except Exception as e:
                logger.error(f"Intruder camera capture error: {e}")

        # 2. Take screenshot
        if _PYAUTOGUI:
            try:
                screenshot_path = os.path.join(INTRUDER_DIR, f"screen_{timestamp}.png")
                screenshot = pyautogui.screenshot()
                screenshot.save(screenshot_path)
                info["screenshot"] = screenshot_path
                logger.info(f"Intruder screenshot saved: {screenshot_path}")
            except Exception as e:
                logger.error(f"Intruder screenshot error: {e}")

        # 3. Send Telegram alert (text + photo)
        if self.telegram_bot and hasattr(self.telegram_bot, 'send_message'):
            try:
                alert_msg = (
                    f"🚨 SECURITY ALERT!\n"
                    f"3 wrong PIN attempts detected at {datetime.now().strftime('%H:%M:%S')}!\n"
                    f"Intruder photo and screenshot captured.\n"
                    f"Location: checking..."
                )
                await self.telegram_bot.send_message(alert_msg)

                # Send intruder photo if send_photo exists
                if hasattr(self.telegram_bot, 'send_photo'):
                    if info["camera_photo"] and os.path.exists(info["camera_photo"]):
                        await self.telegram_bot.send_photo(
                            info["camera_photo"],
                            caption="📸 Intruder captured!"
                        )
                    if info["screenshot"] and os.path.exists(info["screenshot"]):
                        await self.telegram_bot.send_photo(
                            info["screenshot"],
                            caption="🖥️ Screen at time of intrusion"
                        )
            except Exception as e:
                logger.error(f"Telegram alert failed: {e}")

        # 4. Try sending email alert
        try:
            from tools.email_sender import EmailSender
            sender = EmailSender()
            body = (
                f"🚨 JARVIS SECURITY ALERT!\n\n"
                f"3 wrong PIN attempts detected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}!\n\n"
                f"Intruder photo saved: {info.get('camera_photo', 'N/A')}\n"
                f"Screenshot saved: {info.get('screenshot', 'N/A')}\n"
            )
            # Try to send to owner's email if configured
            from config.config import Config
            cfg = Config()
            owner_email = getattr(cfg, 'email_address', '') or getattr(cfg, 'email_user', '')
            if owner_email:
                await sender.send_email(
                    to_email=owner_email,
                    subject="🚨 JARVIS SECURITY ALERT - Intruder Detected!",
                    body=body,
                )
                logger.info(f"Intruder alert email sent to {owner_email}")
        except Exception as e:
            logger.warning(f"Email alert failed: {e}")

        # 5. Log the event
        events = self._config.get("security_events", [])
        events.append({
            "type": "intruder_detected",
            "timestamp": timestamp,
            "camera_photo": info.get("camera_photo"),
            "screenshot": info.get("screenshot"),
        })
        self._config["security_events"] = events[-50:]  # Keep last 50 events
        self._save_config()

        if self._on_intruder:
            self._on_intruder(info)

        return info

    # ── Change PIN ───────────────────────────────────────────
    async def change_pin(self, old_pin: str, new_pin: str) -> str:
        """Change existing PIN."""
        if not self.verify_pin(old_pin):
            return "Purana PIN galat hai, Boss!"

        if len(new_pin) != 6 or not new_pin.isdigit():
            return "Naya PIN 6 digit ka hona chahiye, sirf numbers."

        self._config["pin_hash"] = _hash_pin(new_pin)
        self._config["pin_changed_at"] = datetime.now().isoformat()
        self._save_config()
        logger.info("PIN changed successfully")
        return "PIN successfully change ho gaya, Boss!"

    # ── GPS Tracking ─────────────────────────────────────────
    async def get_device_location(self) -> str:
        """
        Get device location via IP geolocation.
        Returns location info as string.
        """
        try:
            import urllib.request
            import json as _json

            # Use ipinfo.io for geolocation
            url = "https://ipinfo.io/json"
            req = urllib.request.Request(url, headers={"User-Agent": "JARVIS-GOAT/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = _json.loads(resp.read().decode())

            city = data.get("city", "Unknown")
            region = data.get("region", "Unknown")
            country = data.get("country", "Unknown")
            ip = data.get("ip", "Unknown")
            loc = data.get("loc", "Unknown")  # lat,lng
            org = data.get("org", "Unknown")

            location_str = (
                f"📍 Device Location:\n"
                f"  City: {city}, {region}, {country}\n"
                f"  Coordinates: {loc}\n"
                f"  IP: {ip}\n"
                f"  ISP: {org}\n"
                f"  Google Maps: https://maps.google.com/?q={loc}"
            )

            # Save to config
            self._config["last_location"] = {
                "city": city, "region": region, "country": country,
                "ip": ip, "coordinates": loc, "isp": org,
                "timestamp": datetime.now().isoformat(),
            }
            self._save_config()

            logger.info(f"Device location: {city}, {region}, {country}")
            return location_str

        except Exception as e:
            logger.error(f"GPS tracking error: {e}")
            return f"Location track nahi ho paayi: {e}"

    async def send_location_alert(self) -> str:
        """Send device location to Telegram (for theft tracking)."""
        location = await self.get_device_location()

        if self.telegram_bot and hasattr(self.telegram_bot, 'send_message'):
            try:
                await self.telegram_bot.send_message(
                    f"📍 JARVIS Device Location Alert:\n\n{location}"
                )
                return f"Location sent to Telegram.\n{location}"
            except Exception as e:
                logger.error(f"Location alert failed: {e}")

        return location

    # ── Status ───────────────────────────────────────────────
    def get_status(self) -> dict:
        """Get current security status."""
        return {
            "is_locked": self.is_locked,
            "setup_complete": self.is_setup_complete,
            "owner_name": self.owner_name,
            "wrong_attempts": self.wrong_pin_count,
            "auto_lock_timeout": self.auto_lock_timeout,
            "last_owner_seen": self._last_owner_seen,
            "total_security_events": len(self._config.get("security_events", [])),
            "last_location": self._config.get("last_location", {}),
        }
