"""
JARVIS GOAT — Phase 5: Face & Mood Detection
Real-time face detection + emotion recognition using OpenCV and DeepFace.
Provides mood-based greetings and continuous monitoring.

Uses:
  - OpenCV for camera access and face detection (Haar cascade)
  - DeepFace for emotion analysis (happy, sad, angry, surprise, fear, neutral)
"""

import asyncio
import time
import threading
from typing import Optional, Callable, Awaitable

from utils.logger import logger
from utils.error_handler import handle_errors

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False
    logger.warning("OpenCV not installed. Run: pip install opencv-python")

try:
    from deepface import DeepFace
    _DEEPFACE = True
except ImportError:
    _DEEPFACE = False
    logger.warning("DeepFace not installed. Run: pip install deepface tf-keras")


# ── Mood → Greeting mapping ─────────────────────────────────
MOOD_GREETINGS = {
    "happy": [
        "Boss, aap bohot khush lag rahe ho! Kya baat hai, mood accha hai!",
        "Smile dekh ke mera bhi din ban gaya, Boss!",
        "Aaj toh bohot happy mood mein ho, Boss! Kuch accha hua?",
    ],
    "sad": [
        "Boss, aap thoda udaas lag rahe ho. Kya hua? Main hoon na.",
        "Cheer up Boss! Kuch sunao, mood thik kar dete hain.",
        "Boss, sad mat ho. Batao kya problem hai, solve karte hain.",
    ],
    "angry": [
        "Boss, gussa mat ho! Deep breath lo. Main madad karta hoon.",
        "Lagta hai kuch irritating hua hai. Batao kya karna hai.",
        "Boss, calm down. Jo bhi problem hai, milke solve karenge.",
    ],
    "surprise": [
        "Oh! Kuch surprising hua, Boss? Batao kya hai!",
        "Boss, surprised lag rahe ho! Kya hua?",
    ],
    "fear": [
        "Boss, sab theek hai? Tension mat lo, main hoon yahan.",
        "Don't worry Boss, koi problem hai toh batao.",
    ],
    "neutral": [
        "Hello Boss! Kya karna hai aaj?",
        "Boss, aapka AI assistant ready hai. Boliye!",
    ],
    "disgust": [
        "Boss, kuch acha nahi laga? Batao kya change karna hai.",
    ],
}


class FaceMoodDetector:
    """Real-time face detection and mood/emotion analysis."""

    def __init__(self):
        self._camera = None
        self._running = False
        self._last_mood = None
        self._last_detection_time = 0
        self._detection_cooldown = 10  # Seconds between mood announcements
        self._face_cascade = None

        if _CV2:
            # Load Haar cascade for fast face detection
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self._face_cascade = cv2.CascadeClassifier(cascade_path)

    @handle_errors(user_message="Face detection mein problem, Boss.")
    async def detect_mood(
        self,
        speak_callback: Callable[[str], Awaitable] = None,
    ) -> str:
        """Take a single snapshot, detect face and analyze mood."""
        if not _CV2:
            return "OpenCV install karo: pip install opencv-python"
        if not _DEEPFACE:
            return "DeepFace install karo: pip install deepface tf-keras"

        logger.info("Detecting face and mood...")

        result = await asyncio.get_event_loop().run_in_executor(
            None, self._analyze_frame
        )

        if result:
            mood, greeting = result
            self._last_mood = mood
            logger.info(f"Detected mood: {mood}")

            if speak_callback:
                await speak_callback(greeting)
            return greeting
        else:
            return "Face detect nahi ho paaya, Boss. Camera check karo."

    def _analyze_frame(self) -> Optional[tuple]:
        """Capture a frame and analyze emotion (blocking)."""
        cap = None
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                logger.error("Camera not available")
                return None

            # Let camera warm up
            time.sleep(0.5)
            
            # Read a few frames to get a good one
            for _ in range(5):
                ret, frame = cap.read()
            
            if not ret or frame is None:
                return None

            # Analyze emotion using DeepFace
            try:
                analysis = DeepFace.analyze(
                    frame,
                    actions=["emotion"],
                    enforce_detection=False,
                    silent=True,
                )

                if isinstance(analysis, list):
                    analysis = analysis[0]

                dominant_emotion = analysis.get("dominant_emotion", "neutral")

                # Get greeting for this mood
                import random
                greetings = MOOD_GREETINGS.get(dominant_emotion, MOOD_GREETINGS["neutral"])
                greeting = random.choice(greetings)

                return (dominant_emotion, greeting)

            except Exception as e:
                logger.warning(f"DeepFace analysis error: {e}")
                return ("neutral", "Hello Boss! Camera se face detect hua, mood analyze nahi ho paaya.")

        except Exception as e:
            logger.error(f"Camera error: {e}")
            return None
        finally:
            if cap:
                cap.release()

    @handle_errors(user_message="Live detection mein problem, Boss.")
    async def start_live_detection(
        self,
        speak_callback: Callable[[str], Awaitable] = None,
        duration: int = 30,
    ) -> str:
        """
        Start live face detection with overlay window.
        Shows bounding box + detected emotion on screen.
        
        Args:
            duration: How many seconds to run (default 30)
        """
        if not _CV2:
            return "OpenCV install karo: pip install opencv-python"

        logger.info(f"Starting live face detection for {duration}s...")
        self._running = True

        def _run_live():
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return

            start_time = time.time()
            last_emotion = "detecting..."
            frame_count = 0

            while self._running and (time.time() - start_time) < duration:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1

                # Detect faces with Haar cascade (fast, every frame)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self._face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
                )

                # Analyze emotion every 30 frames (roughly every 1 second)
                if frame_count % 30 == 0 and _DEEPFACE:
                    try:
                        analysis = DeepFace.analyze(
                            frame, actions=["emotion"],
                            enforce_detection=False, silent=True,
                        )
                        if isinstance(analysis, list):
                            analysis = analysis[0]
                        last_emotion = analysis.get("dominant_emotion", "neutral")
                    except Exception:
                        pass

                # Draw bounding boxes
                for (x, y, w, h) in faces:
                    # Neon cyan box
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 212, 0), 2)

                    # Emotion label
                    label = f"Mood: {last_emotion}"
                    cv2.putText(
                        frame, label, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 136), 2
                    )

                # Title bar
                cv2.putText(
                    frame, "JARVIS Vision | Press Q to quit",
                    (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 212, 255), 1
                )

                # Show remaining time
                remaining = int(duration - (time.time() - start_time))
                cv2.putText(
                    frame, f"Time: {remaining}s",
                    (frame.shape[1] - 120, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 212, 255), 1
                )

                cv2.imshow("JARVIS - Face Detection", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # Q or ESC
                    break

            cap.release()
            cv2.destroyAllWindows()

        # Run in thread to not block asyncio
        thread = threading.Thread(target=_run_live, daemon=True)
        thread.start()

        return f"Live face detection chalu hai {duration} seconds ke liye, Boss! Q dabao band karne ke liye."

    async def stop_live_detection(self) -> str:
        """Stop live face detection."""
        self._running = False
        return "Live detection band kar diya, Boss."

    @handle_errors(user_message="Greeting mein problem, Boss.")
    async def smart_greeting(
        self,
        speak_callback: Callable[[str], Awaitable] = None,
    ) -> str:
        """
        Detect user's face and mood, then greet accordingly.
        Perfect for startup greeting.
        """
        result = await self.detect_mood(speak_callback)
        return result

    @property
    def last_mood(self) -> Optional[str]:
        return self._last_mood
