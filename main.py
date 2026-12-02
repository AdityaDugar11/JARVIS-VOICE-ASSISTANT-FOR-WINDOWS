"""
JARVIS GOAT — Main Entry Point & Orchestrator
The heart of the system: startup, main loop, and shutdown.
"""

import asyncio
import signal
import sys
import os
from datetime import datetime
from pathlib import Path

# Fix encoding for Windows terminals
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# PyInstaller-aware path resolution
if getattr(sys, 'frozen', False):
    # Running as bundled .exe
    BASE_DIR = os.path.dirname(sys.executable)
    os.chdir(BASE_DIR)
    sys.path.insert(0, BASE_DIR)
    # Also add _MEIPASS for bundled data
    if hasattr(sys, '_MEIPASS'):
        sys.path.insert(0, sys._MEIPASS)
else:
    # Running as normal Python script
    BASE_DIR = str(Path(__file__).parent)
    sys.path.insert(0, BASE_DIR)

from config import Config
from utils.logger import logger, action_logger
from utils.error_handler import install_global_handler, OllamaError
from brain.ollama_client import OllamaClient
from brain.personality import build_system_prompt
from brain.intent_parser import parse_llm_response, is_destructive
from tools.desktop_control import DesktopControl
from tools.code_writer import CodeWriter
from tools.whatsapp_control import WhatsAppControl
from tools.screen_analyzer import ScreenAnalyzer
from tools.reminder import ReminderManager
from tools.window_manager import WindowManager
from tools import notes as notes_tool
from tools.app_installer import AppInstaller
from tools.face_detector import FaceMoodDetector
from tools.face_memory import FaceMemory
from tools.screen_share import ScreenShare
from tools.omniscient_vision import OmniscientVision
from brain.deep_personality import DeepPersonality
from tools.multimodal import MultiModalEngine
from tools.communication_hub import UnifiedInbox, MeetingScheduler, SmartHomeControl
from server.jarvis_server import JarvisCompanionServer
from tools.folder_organizer import FolderOrganizer
from tools.clipboard_manager import ClipboardHistory
from tools.ocr_reader import OCRReader
from tools.macros_scheduler import VoiceMacros, TaskScheduler
from tools.email_sender import EmailSender
from tools.live_search import LiveSearch
from tools.web_builder import WebBuilder
from tools.presentation_maker import PresentationMaker
from tools.ai_media import AIMediaGenerator
from tools.health_monitor import HealthMonitor
from tools.smart_research import SmartResearch
from tools.context_actions import ContextActions
from tools.finance_tracker import FinanceTracker
from tools.instagram_creator import InstagramCreator
from tools.mouse_control import MouseController
from tools.creative_engine import CreativeEngine
from tools.autonomous_agent import AutonomousAgent
from tools.self_improver import SelfImprover
from tools.spatial_computing import SpatialComputing
from brain.singularity import SingularityEngine
from ui.ar_window import ARWindow
from tools.emotion_ai import EmotionAI
from ui.hud_overlay import HUDOverlay
from tools.desktop_manager import FocusMode, WindowManager as WindowLayoutManager, ProductivityTracker, FileIntelligence
from tools.coding_copilot import CodingCopilot
from tools.jarvis_final import VisionMaster, SystemIntelligence, SocialIntelligence, ConversationEngine
from tools.pdf_master import PDFMaster
from voice.tts_engine import TTSEngine
from voice.stt_engine import STTEngine
from memory.database import MemoryDB
from security.confirmation import (
    needs_confirmation,
    request_voice_confirmation,
    request_text_confirmation,
)


# ── Banner ─────────────────────────────────────────────────────
BANNER = """
 ============================================
       J A R V I S   G O A T
       Fully Local AI Voice Assistant
              Powered by Ollama
 ============================================
"""


def _get_greeting(user_name: str) -> str:
    """Generate a time-appropriate Hinglish greeting."""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        time_greet = "Good morning"
    elif 12 <= hour < 17:
        time_greet = "Good afternoon"
    elif 17 <= hour < 21:
        time_greet = "Good evening"
    else:
        time_greet = "Good night"
    return f"{time_greet} {user_name}!"


def _get_system_info() -> str:
    """Get a brief system status summary."""
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory().percent
        info = f"CPU {cpu}% hai, memory {mem}% use ho rahi hai"
        battery = psutil.sensors_battery()
        if battery:
            b_pct = battery.percent
            charging = "charging" if battery.power_plugged else "discharging"
            info += f", battery {b_pct}% ({charging})"
        return info
    except ImportError:
        return "System info unavailable"
    except Exception:
        return "System info check mein error aaya"


class JarvisAssistant:
    """Main JARVIS orchestrator."""

    def __init__(self):
        self.config = Config()
        self.ollama: OllamaClient = None
        self.tts: TTSEngine = None
        self.stt: STTEngine = None
        self.memory: MemoryDB = None
        self.code_writer: CodeWriter = None
        self.screen_analyzer: ScreenAnalyzer = None
        self.reminder_manager = ReminderManager()
        self.face_detector = FaceMoodDetector()
        self.face_memory = FaceMemory()
        self.clipboard_manager = ClipboardHistory()
        self.voice_macros = VoiceMacros()
        self.task_scheduler = TaskScheduler()
        self.screen_share = ScreenShare()
        self.omniscient_vision = OmniscientVision()
        self.personality = DeepPersonality()
        self.multimodal = MultiModalEngine()
        self.unified_inbox = UnifiedInbox()
        self.meeting_scheduler = MeetingScheduler()
        self.smart_home = SmartHomeControl()
        self.health_monitor = HealthMonitor()
        self.smart_research = SmartResearch()
        self.context_actions = ContextActions()
        self.finance_tracker = FinanceTracker()
        self.instagram_creator = InstagramCreator()
        self.mouse_controller = MouseController()
        self.creative_engine = CreativeEngine()
        self.autonomous_agent = AutonomousAgent()
        self.self_improver = SelfImprover()
        self.spatial = SpatialComputing()
        self.singularity = SingularityEngine()
        self.ar_window = ARWindow()
        self.emotion_ai = EmotionAI()
        self.hud = HUDOverlay()
        self.focus_mode = FocusMode()
        self.window_manager = WindowLayoutManager()
        self.productivity = ProductivityTracker()
        self.file_intel = FileIntelligence()
        self.coding = CodingCopilot()
        self.vision_master = VisionMaster()
        self.sys_intel = SystemIntelligence()
        self.social = SocialIntelligence()
        self.convo_engine = ConversationEngine()
        self.pdf = PDFMaster()
        self.presentation = PresentationMaker()
        self.companion_server = None
        self.telegram_bot = None
        self._biometric = None    # Set by dashboard after init
        self._running = False
        self._use_mic = True
        self._mic_enabled = True  # Mic is disabled while JARVIS speaks
        self._mic_muted = False   # UI mute toggle (user can mute from dashboard)
        self._dashboard = None    # Reference to dashboard for camera/vision

        # UI event callbacks (set by dashboard)
        self._on_user_input = None     # Called when user speaks/types
        self._on_jarvis_reply = None   # Called when JARVIS replies
        self._on_status_change = None  # Called on status changes
        self._on_mic_state = None      # Called when mic state changes

    def set_ui_callbacks(self, on_user=None, on_reply=None, on_status=None, on_mic=None):
        """Set callback functions for UI integration."""
        self._on_user_input = on_user
        self._on_jarvis_reply = on_reply
        self._on_status_change = on_status
        self._on_mic_state = on_mic

    def _notify_ui(self, event_type, data):
        """Send event to UI + print to terminal."""
        try:
            # Always print conversations to terminal
            if event_type == "user":
                print(f"\n🎤 You: {data}")
                if self._on_user_input:
                    self._on_user_input(data)
            elif event_type == "reply":
                print(f"🤖 JARVIS: {data}\n")
                if self._on_jarvis_reply:
                    self._on_jarvis_reply(data)
            elif event_type == "status" and self._on_status_change:
                self._on_status_change(data)
            elif event_type == "mic" and self._on_mic_state:
                self._on_mic_state(data)
        except Exception:
            pass  # UI might be closing

    async def process_text_input(self, text: str) -> str:
        """Process a text command from the dashboard. Returns JARVIS's reply."""
        if not text or not text.strip():
            return ""
        self._notify_ui("user", text)
        self.memory.save_message("user", text)

        history = self.memory.get_recent_messages(self.config.conversation_window)
        system_prompt = build_system_prompt(
            user_name=self.config.user_name,
            language=self.config.language,
        )
        now = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        system_prompt += f"\n\nCurrent date and time: {now}"

        # Inject screen context if screen sharing is active
        if self.screen_share and self.screen_share.is_active:
            screen_ctx = self.screen_share.get_screen_context()
            if screen_ctx:
                system_prompt += f"\n\n[LIVE SCREEN CONTEXT]: The user's screen currently shows: {screen_ctx}"

        patterns = self.memory.get_learned_patterns(5)
        if patterns:
            system_prompt += "\n\nPrevious successful commands (learn from these):\n"
            for p in patterns:
                system_prompt += f"- User said: \"{p['command']}\" -> Action: {p['action']}\n"

        response = await self.ollama.chat(messages=history, system_prompt=system_prompt)
        if not response:
            return "Sorry Boss, soch nahi paaya."

        intent = parse_llm_response(response)

        if intent.action != "conversation":
            result = await self._execute_action(intent.action, intent.params)
            self.memory.save_message("assistant", intent.response or result)
            self.memory.save_learned_pattern(text, intent.action, intent.params)
            reply = f"{intent.response}\n{result}" if intent.response else result
        else:
            reply = intent.response
            self.memory.save_message("assistant", reply)

        self._notify_ui("reply", reply)
        await self._speak(reply)
        return reply

    async def initialize(self):
        """Initialize all components."""
        print(BANNER)
        logger.info("Initializing JARVIS GOAT...")

        # ── Config Validation
        warnings = self.config.validate()
        for w in warnings:
            logger.warning(w)
        logger.info("Configuration loaded")

        # ── Ollama LLM
        self.ollama = OllamaClient(
            host=self.config.ollama_host,
            model=self.config.ollama_model,
            timeout=self.config.ollama_timeout,
        )
        try:
            await self.ollama.health_check()
        except OllamaError as e:
            logger.error(str(e))
            print(f"\nOllama not available yet. Retrying...")
            # Retry up to 3 times with 5 second waits
            connected = False
            for attempt in range(3):
                print(f"   Retry {attempt + 1}/3 — waiting 5 seconds...")
                await asyncio.sleep(5)
                try:
                    await self.ollama.health_check()
                    connected = True
                    print("   Connected to Ollama!")
                    break
                except OllamaError:
                    pass

            if not connected:
                print(f"\nOllama is not running or model '{self.config.ollama_model}' not found.")
                print(f"   1. Start Ollama: ollama serve")
                print(f"   2. Pull model:   ollama pull {self.config.ollama_model}")
                print(f"   3. Then restart JARVIS\n")
                sys.exit(1)

        # ── Memory
        self.memory = MemoryDB(self.config.db_path)
        self.memory.initialize()

        # ── Code Writer
        self.code_writer = CodeWriter()

        # ── Screen Analyzer (uses same multimodal model — no separate vision model needed)
        self.screen_analyzer = ScreenAnalyzer(
            ollama_host=self.config.ollama_host,
            vision_model=self.config.ollama_model,
            fallback_model=self.config.ollama_model,
        )
        logger.info("Screen Analyzer ready")

        # ── Screen Share (connect ollama for vision)
        self.screen_share.set_ollama(self.ollama)

        # ── Omniscient Vision (Phase 3)
        self.omniscient_vision.ollama = self.ollama
        self.omniscient_vision.face_memory = self.face_memory
        logger.info("Omniscient Vision ready")

        # ── Deep Personality (Phase 4)
        self.personality.memory_db = self.memory
        logger.info("Deep Personality ready")

        # ── TTS
        self.tts = TTSEngine(
            voice_hindi=self.config.tts_voice_hindi,
            voice_english=self.config.tts_voice_english,
            rate=self.config.tts_rate,
            temp_dir=self.config.temp_dir,
        )
        logger.info("Text-to-Speech engine ready")

        # ── STT
        self.stt = STTEngine(
            language=self.config.stt_language,
            timeout=self.config.stt_timeout,
            phrase_limit=self.config.stt_phrase_limit,
        )
        if self.stt.check_microphone():
            logger.info("Microphone detected")
            self._use_mic = True
        else:
            logger.warning("No microphone found - using text input mode")
            self._use_mic = False

        # ── Telegram Bot (runs in background)
        await self._start_telegram()

        # ── Phase 6: Start clipboard monitoring + task scheduler
        self.clipboard_manager.start_monitoring()
        logger.info("Clipboard monitoring started")

        self.task_scheduler.set_command_handler(self._process_command)
        asyncio.ensure_future(self.task_scheduler.start_scheduler(self._speak))
        logger.info("Task scheduler started")

        # ── Phase 5: Companion App Server (background, start only once)
        if self.companion_server is None:
            try:
                self.companion_server = JarvisCompanionServer(jarvis_engine=self)
                asyncio.ensure_future(self.companion_server.start())
                logger.info("Companion server started")
            except Exception as e:
                logger.warning(f"Companion server not started: {e}")

        # ── Phase 10: Singularity Engine
        self.singularity.ollama = self.ollama
        self.singularity.memory = self.memory
        self.singularity.config = self.config
        self.ar_window = ARWindow(spatial_engine=self.spatial)
        logger.info("Singularity Engine ready")

        logger.info("JARVIS GOAT initialized successfully!")

    async def _start_telegram(self):
        """Start Telegram bot if configured."""
        token = self.config.telegram_token
        admin_id = self.config.telegram_admin_id
        if not token or not admin_id:
            logger.info("Telegram bot not configured - skipping")
            return

        try:
            from tools.telegram_bot import TelegramBot
            self.telegram_bot = TelegramBot(
                token=token,
                admin_id=admin_id,
                command_handler=self._process_command_for_telegram,
            )
            await self.telegram_bot.start()
            logger.info("Telegram bot started")
        except Exception as e:
            logger.warning(f"Telegram bot failed to start: {e}")

    async def _process_command_for_telegram(self, command: str) -> str:
        """Process a command from Telegram and return text result."""
        self.memory.save_message("user", f"[Telegram] {command}")

        history = self.memory.get_recent_messages(self.config.conversation_window)
        system_prompt = build_system_prompt(
            user_name=self.config.user_name,
            language=self.config.language,
        )
        now = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        system_prompt += f"\n\nCurrent date and time: {now}"

        # Add learned patterns as context
        patterns = self.memory.get_learned_patterns(5)
        if patterns:
            system_prompt += "\n\nPrevious successful commands (learn from these):\n"
            for p in patterns:
                system_prompt += f"- User said: \"{p['command']}\" -> Action: {p['action']}\n"

        response = await self.ollama.chat(messages=history, system_prompt=system_prompt)
        if not response:
            return "Sorry Boss, soch nahi paaya."

        intent = parse_llm_response(response)

        if intent.action != "conversation":
            result = await self._execute_action(intent.action, intent.params)
            
            # If the user asked for a screenshot on Telegram, auto-send it
            if intent.action in ("screenshot", "take_screenshot"):
                # Extract path from result (e.g. "Screenshot le liya...: C:\...")
                if ":" in result:
                    path_part = result.split(":", 1)[1].strip()
                    if os.path.exists(path_part):
                        await self.telegram_bot.send_photo(path_part)
                        result += "\nTelegram pe photo bhej di!"
            
            self.memory.save_message("assistant", intent.response or result)
            # Learn from this
            self.memory.save_learned_pattern(command, intent.action, intent.params)
            return f"{intent.response}\n{result}" if intent.response else result
        else:
            self.memory.save_message("assistant", intent.response)
            return intent.response

    async def _startup_greeting(self):
        """Greet the user with system status."""
        greeting = _get_greeting(self.config.user_name)
        sys_info = _get_system_info()
        full_greeting = (
            f"{greeting} Main JARVIS hoon, aapka AI assistant. "
            f"{sys_info}. Boliye, kya karna hai?"
        )

        print(f"\n{'='*60}")
        print(f"  {full_greeting}")
        print(f"{'='*60}\n")

        await self._speak(full_greeting)

    # ── Speak with mic coordination ────────────────────────────
    async def _speak(self, text: str):
        """Speak text and manage mic state — mic OFF while speaking, ON after."""
        self._mic_enabled = False
        self._notify_ui("mic", "speaking")
        try:
            await self.tts.speak(text, wait=True)
        finally:
            self._mic_enabled = True
            self._notify_ui("mic", "listening")

    async def run(self):
        """Main run loop."""
        await self.initialize()

        # Auto-start HUD overlay
        try:
            self.hud = HUDOverlay(jarvis=self)
            self.hud.start()
            logger.info("HUD Overlay auto-started")
        except Exception as e:
            logger.warning(f"HUD auto-start failed: {e}")

        await self._startup_greeting()

        self._running = True
        action_logger.info("JARVIS session started")

        if self._use_mic:
            await self._run_voice_mode()
        else:
            await self._run_text_mode()

    # ── Voice Mode (continuous — no wake word) ─────────────────
    async def _run_voice_mode(self):
        """
        Continuous voice mode — always listening.
        Mic is ON when JARVIS is not speaking, OFF while speaking.
        No wake word needed.
        """
        print("Listening continuously... (Ctrl+C to quit)")
        print("   Just speak — no wake word needed!\n")

        while self._running:
            try:
                # Only listen when mic is enabled (not while speaking)
                if not self._mic_enabled:
                    await asyncio.sleep(0.1)
                    continue

                # Check if UI muted the mic
                if self._mic_muted:
                    await asyncio.sleep(0.3)
                    continue

                self._notify_ui("mic", "listening")

                # Listen for command
                command = await self.stt.listen_once()

                if not command or not command.strip():
                    continue

                # Got a command!
                print(f"You said: {command}")
                logger.info(f"Voice command: {command}")
                self._notify_ui("user", command)

                # Check for exit commands
                if command.strip().lower() in ("exit", "quit", "bye", "band karo", "jarvis band karo"):
                    await self._speak("Alvida Boss! Phir milte hain.")
                    break

                await self._process_command(command.strip())

            except asyncio.CancelledError:
                break
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Voice loop error: {e}")
                await asyncio.sleep(0.5)

    # ── Text Mode (fallback) ───────────────────────────────────
    async def _run_text_mode(self):
        """Run in text input mode (no microphone)."""
        print("Text mode active (no microphone detected)")
        print("   Type your commands below. Type 'exit' to quit.\n")

        while self._running:
            try:
                user_input = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: input(f"{self.config.user_name}: ")
                )

                if not user_input or not user_input.strip():
                    continue

                if user_input.strip().lower() in ("exit", "quit", "bye", "band karo"):
                    await self._speak("Alvida Boss! Phir milte hain.")
                    break

                await self._process_command(user_input.strip())

            except (EOFError, KeyboardInterrupt):
                break
            except Exception as e:
                logger.error(f"Text loop error: {e}")
                continue

    # ── Command Processing ─────────────────────────────────────
    async def _process_command(self, command: str):
        """Process a user command through the LLM and execute actions."""
        # Save user message
        self.memory.save_message("user", command)

        # Build context from memory
        history = self.memory.get_recent_messages(self.config.conversation_window)
        system_prompt = build_system_prompt(
            user_name=self.config.user_name,
            language=self.config.language,
        )

        # Add current time context
        now = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        system_prompt += f"\n\nCurrent date and time: {now}"

        # Add learned patterns as context so JARVIS learns
        patterns = self.memory.get_learned_patterns(5)
        if patterns:
            system_prompt += "\n\nPrevious successful commands (learn from these):\n"
            for p in patterns:
                system_prompt += f"- User said: \"{p['command']}\" -> Action: {p['action']}\n"

        # ── Phase 4: Inject emotional + personality context ──
        personality_ctx = self.personality.build_personality_context(command)
        if personality_ctx:
            system_prompt += personality_ctx

        # ── Phase 5: Inject personality mode context ──
        mode_ctx = self.multimodal.get_personality_context()
        if mode_ctx:
            system_prompt += mode_ctx

        # ── Phase 5: Inject meeting reminder if upcoming ──
        meeting_ctx = self.meeting_scheduler.get_meeting_reminder_context()
        if meeting_ctx:
            system_prompt += meeting_ctx

        # Log action event for behavioral learning
        self.personality.log_action_event("voice_command", {"text": command[:100]})

        # Send to Ollama
        print("Thinking...")

        # ── Real-time data: search web for factual queries ──
        if LiveSearch.is_factual_query(command):
            print("Searching for real-time data...")
            live_data = await LiveSearch.search(command)
            if live_data:
                system_prompt += (
                    f"\n\nIMPORTANT REAL-TIME DATA from web search "
                    f"(use this to answer the user's question accurately):\n{live_data}"
                )
                logger.info(f"Injected live data: {live_data[:100]}...")

        response = await self.ollama.chat(
            messages=history,
            system_prompt=system_prompt,
        )

        if not response:
            await self._speak("Sorry Boss, soch nahi paaya. Dobara try karte hain.")
            return

        # Parse the response
        intent = parse_llm_response(response)

        # Handle actions vs conversation
        if intent.action != "conversation":
            await self._handle_action(intent, command)
        else:
            # Pure conversation
            reply = intent.response
            self.memory.save_message("assistant", reply)
            # Phase 4: auto-detect important conversations
            self.personality.auto_detect_importance(command, reply)
            print(f"JARVIS: {reply}\n")
            self._notify_ui("reply", reply)
            await self._speak(reply)

    def _get_camera_frame(self):
        """Get the latest camera frame from the dashboard, or None."""
        try:
            if (self._dashboard and
                    hasattr(self._dashboard, '_camera_active') and
                    self._dashboard._camera_active and
                    hasattr(self._dashboard, '_latest_frame') and
                    self._dashboard._latest_frame is not None):
                return self._dashboard._latest_frame.copy()
        except Exception:
            pass
        return None

    async def _camera_vision(self, prompt: str = "What do you see?") -> str:
        """Capture camera frame and analyze it with the main multimodal model."""
        import base64

        # Check if dashboard camera is available
        if not self._dashboard or not self._dashboard._camera_active:
            return "Boss, camera on nahi hai. Pehle camera button se camera on karo, phir poochho."

        if self._dashboard._latest_frame is None:
            return "Camera se frame capture nahi ho paya. Camera check karo."

        try:
            import cv2

            # Get current frame from dashboard
            frame = self._dashboard._latest_frame.copy()

            # Encode as base64 JPEG for Ollama
            _, buf = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            img_b64 = base64.b64encode(buf).decode('utf-8')

            logger.info(f"Camera vision query: {prompt}")

            vision_prompt = (
                f"You are JARVIS, a personal AI assistant. Your owner is Aditya Dugar. "
                f"The user is showing you something through their live camera. "
                f"Answer the user's question based on what you see in the image. "
                f"Be specific, concise, and answer in Hinglish (Hindi + English mix). "
                f"Do NOT use any markdown, bold, or special characters. Just plain text. "
                f"User's question: {prompt}"
            )

            # Use the same multimodal model (gemma4 supports vision — no model swap needed)
            try:
                response = await self.ollama.chat(
                    messages=[{
                        "role": "user",
                        "content": vision_prompt,
                        "images": [img_b64],
                    }],
                    system_prompt=(
                        "You are JARVIS AI assistant with camera vision. "
                        "Describe what you see clearly in Hinglish. "
                        "Do NOT use markdown, bold, asterisks, or special characters."
                    ),
                )
                if response:
                    logger.info(f"Vision result: {response[:100]}...")
                    return response
            except Exception as e:
                logger.warning(f"Camera vision failed: {e}")

            # Fallback: face detector
            try:
                mood_result = await self.face_detector.detect_mood(speak_callback=None)
                return f"Camera se dekh raha hoon. {mood_result}"
            except Exception:
                return "Vision model se response nahi mila, Boss. Thodi der mein try karo."

        except Exception as e:
            logger.error(f"Camera vision error: {e}")
            return f"Camera vision mein error aaya: {e}"

    async def _handle_action(self, intent, original_command: str = ""):
        """Handle a parsed action intent."""
        action = intent.action
        params = intent.params
        response = intent.response

        # Check if confirmation needed
        if self.config.confirm_destructive and needs_confirmation(action, params):
            desc = f"{action} ({params})"
            if self._use_mic:
                confirmed = await request_voice_confirmation(
                    self.stt, self.tts, desc, self.config.confirmation_timeout
                )
            else:
                confirmed = await request_text_confirmation(desc)

            if not confirmed:
                self.memory.save_message("assistant", "Action cancelled by user.")
                return

        # Phase 10: Ethical check
        if hasattr(self, 'singularity') and self.singularity:
            ethics = self.singularity.ethical_check(f"{action} {params}")
            if not ethics["safe"]:
                await self._speak(ethics["reason"])
                self._notify_ui("reply", ethics["reason"])
                return

        # Log the action
        self.memory.log_action(action, params)

        # Execute the action + track timing
        import time as _time
        _start_t = _time.time()
        result = await self._execute_action(action, params)
        _duration = (_time.time() - _start_t) * 1000

        # Phase 10: Track command in singularity
        if hasattr(self, 'singularity') and self.singularity:
            self.singularity.track_command(
                action, original_command, _duration, error=not bool(result))

        # Learn from this successful command
        if result and original_command:
            self.memory.save_learned_pattern(original_command, action, params)

        # Build the full reply for UI (LLM response + action result)
        full_reply = ""
        speak_text = ""
        
        if response:
            speak_text = response
            full_reply = response
            if result and action != "conversation":
                full_reply += f"\n{result}"
        elif result:
            speak_text = result
            full_reply = result

        if full_reply:
            self.memory.save_message("assistant", full_reply)
            print(f"JARVIS: {full_reply}")

            # Notify UI so it shows in communication log
            self._notify_ui("reply", full_reply)

            # Speak only the speak_text (summarize if too long)
            if len(speak_text) > 400:
                speak_text = speak_text[:400] + "... baaki details screen pe dekh lo, Boss."
            
            if speak_text:
                await self._speak(speak_text)

    async def _execute_action(self, action: str, params: dict) -> str:
        """Execute a parsed action using tools."""
        logger.info(f"Executing action: {action} | params: {params}")
        action_logger.info(f"ACTION_EXECUTED: {action} | params: {params}")

        dc = DesktopControl()

        # Bug 3 fix: global path normalizer for hallucinated usernames
        actual_user = os.path.basename(os.path.expanduser("~"))
        for k, v in params.items():
            if isinstance(v, str):
                if "Users\\Aditya" in v:
                    params[k] = v.replace("Users\\Aditya", f"Users\\{actual_user}")
                if "Users/Aditya" in v:
                    params[k] = v.replace("Users/Aditya", f"Users/{actual_user}")

        # Helper to get the latest screenshot
        def get_latest_screenshot():
            save_dir = os.path.join(os.path.expanduser("~"), "Desktop", "JARVIS GOAT", "screenshots")
            if os.path.exists(save_dir):
                files = [os.path.join(save_dir, f) for f in os.listdir(save_dir) if f.endswith(".png")]
                if files:
                    return max(files, key=os.path.getctime)
            return None

        # Resolve 'latest_screenshot' parameter
        for k, v in params.items():
            if isinstance(v, str) and v.lower() == "latest_screenshot":
                latest_ss = get_latest_screenshot()
                if latest_ss:
                    params[k] = latest_ss

        try:
            if action == "conversation":
                return params.get("response", "")
            
            elif action == "send_telegram":
                if not hasattr(self, "telegram_bot") or not self.telegram_bot:
                    return "Telegram bot is not active, Boss."
                msg = params.get("message", "")
                fp = params.get("file_path")
                
                # If they explicitly ask to send a screenshot but no file_path was mapped by LLM:
                if not fp and ("screenshot" in msg.lower() or "photo" in msg.lower()):
                    fp = get_latest_screenshot()

                if fp and not os.path.exists(fp):
                    return f"'{os.path.basename(fp)}' file nahi mili, Boss."

                if fp and os.path.exists(fp):
                    ext = os.path.splitext(fp)[1].lower()
                    if ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.pdf', '.mp4']:
                        await self.telegram_bot.send_photo(fp, caption=msg)
                    else:
                        await self.telegram_bot.send_document(fp, caption=msg)
                    return f"Telegram pe {os.path.basename(fp)} bhej diya, Boss."
                elif msg:
                    await self.telegram_bot.send_message(msg)
                    return "Telegram pe message bhej diya, Boss."
                return "Telegram pe bhejne ke liye kuch nahi mila."

            elif action == "open_app":
                return await dc.open_application(params.get("app_name", ""))

            elif action == "close_app":
                return await dc.close_application(params.get("app_name", ""))

            elif action == "focus_app":
                return await dc.focus_application(params.get("app_name", ""))

            elif action == "write_code":
                # Generate code and write it
                return await self.code_writer.generate_and_write(
                    ollama_client=self.ollama,
                    description=params.get("description", ""),
                    target=params.get("target", "notepad"),
                    project_name=params.get("project_name", "my_project"),
                    language=params.get("language"),
                )

            elif action == "volume":
                level = params.get("level", 50)
                return await dc.set_volume(level)

            elif action == "brightness":
                level = params.get("level", 50)
                return await dc.set_brightness(int(level))

            elif action == "system":
                return await dc.system_control(params.get("command", ""))

            elif action == "keyboard":
                return await dc.keyboard_shortcut(params.get("keys", ""))

            elif action == "type_text":
                return await dc.type_text(params.get("text", ""))

            elif action == "type_in_notepad":
                return await dc.type_in_notepad(params.get("text", ""))

            elif action in ("screenshot", "take_screenshot"):
                return await dc.take_screenshot(params.get("path"))

            elif action == "file":
                return await dc.file_operation(
                    params.get("operation", ""),
                    params.get("path", ""),
                    params.get("content")
                )

            elif action == "search" or action == "search_web":
                return await dc.search_google(params.get("query", ""))

            elif action == "play_media":
                return await dc.play_media(
                    params.get("query", ""),
                    params.get("platform", "youtube")
                )

            elif action == "system_status":
                return dc.format_system_status(self.config.language)

            elif action == "whatsapp_message":
                wa = WhatsAppControl()
                return await wa.send_message(
                    params.get("contact", ""),
                    params.get("message", "")
                )

            elif action == "whatsapp_file":
                wa = WhatsAppControl()
                return await wa.send_file(
                    params.get("contact", ""),
                    params.get("file_path")
                )

            elif action == "whatsapp_call":
                wa = WhatsAppControl()
                call_type = params.get("call_type", "voice")
                if call_type == "video":
                    return await wa.video_call(params.get("contact", ""))
                else:
                    return await wa.voice_call(params.get("contact", ""))

            elif action == "scroll":
                return await dc.scroll(
                    params.get("direction", "down"),
                    int(params.get("amount", 3))
                )

            elif action == "start_scrolling":
                return await dc.start_auto_scroll(
                    params.get("direction", "down")
                )

            elif action == "stop_scrolling":
                return await dc.stop_auto_scroll()

            elif action == "analyze_screen":
                result = await self.screen_analyzer.analyze_screen(
                    params.get("prompt")
                )
                return result

            elif action == "translate_screen":
                result = await self.screen_analyzer.translate_screen(
                    params.get("language", "Hindi")
                )
                return result

            # ── Phase 3: Timers & Reminders ──
            elif action == "set_timer":
                return await self.reminder_manager.set_timer(
                    seconds=int(params.get("seconds", 60)),
                    message=params.get("message", "Timer done!"),
                    speak_callback=self._speak,
                )

            elif action == "set_reminder":
                return await self.reminder_manager.set_reminder(
                    minutes=int(params.get("minutes", 5)),
                    message=params.get("message", "Reminder!"),
                    speak_callback=self._speak,
                )

            elif action == "list_reminders":
                return self.reminder_manager.list_reminders()

            # ── Phase 3: Notes ──
            elif action == "save_note":
                return await notes_tool.save_note(
                    content=params.get("content", ""),
                    title=params.get("title"),
                )

            elif action == "list_notes":
                return await notes_tool.list_notes()

            elif action == "search_notes":
                return await notes_tool.search_notes(
                    params.get("query", "")
                )

            # ── Phase 3: Window Manager ──
            elif action == "snap_window":
                wm = WindowManager()
                return await wm.snap_window(params.get("direction", "left"))

            elif action == "minimize_all":
                wm = WindowManager()
                return await wm.minimize_all()

            elif action == "task_view":
                wm = WindowManager()
                return await wm.task_view()

            elif action == "new_desktop":
                wm = WindowManager()
                return await wm.new_virtual_desktop()

            elif action == "switch_desktop":
                wm = WindowManager()
                return await wm.switch_desktop(params.get("direction", "next"))

            # ── Phase 5: App Installer ──
            elif action == "install_app":
                installer = AppInstaller()
                return await installer.install_app(
                    params.get("app_name", ""),
                    params.get("source", "auto"),
                )

            elif action == "uninstall_app":
                installer = AppInstaller()
                return await installer.uninstall_app(params.get("app_name", ""))

            elif action == "install_store_app":
                installer = AppInstaller()
                return await installer.install_app(
                    params.get("app_name", ""),
                    source="store",
                )

            # ── Phase 5: Face & Mood Detection ──
            elif action == "detect_mood":
                return await self.face_detector.detect_mood(
                    speak_callback=self._speak,
                )

            elif action == "live_face_detection":
                return await self.face_detector.start_live_detection(
                    speak_callback=self._speak,
                    duration=int(params.get("duration", 30)),
                )

            elif action == "stop_face_detection":
                return await self.face_detector.stop_live_detection()

            elif action == "smart_greeting":
                return await self.face_detector.smart_greeting(
                    speak_callback=self._speak,
                )

            # ── Camera Vision (what do you see / what's in my hand) ──
            elif action == "camera_vision":
                return await self._camera_vision(
                    params.get("prompt", "What do you see in this image?")
                )

            # ── Face Memory (remember/recognize people) ──
            elif action == "learn_face":
                return await self.face_memory.learn_face(
                    name=params.get("name", ""),
                    relationship=params.get("relationship", ""),
                    dashboard=self._dashboard,
                )

            elif action == "recognize_face":
                return await self.face_memory.who_is_this(
                    dashboard=self._dashboard,
                )

            elif action == "list_known_faces":
                return await self.face_memory.list_known_faces()

            elif action == "forget_face":
                return await self.face_memory.forget_face(
                    params.get("name", ""),
                )

            elif action == "update_person":
                return await self.face_memory.update_person_details(
                    name=params.get("name", ""),
                    details=params.get("details", {}),
                )

            # ── Phase 2: Security ──
            elif action == "setup_security":
                if self._biometric:
                    return await self._biometric.setup(
                        pin=params.get("pin", ""),
                        owner_name=params.get("name", "Aditya Dugar"),
                        dashboard=self._dashboard,
                    )
                return "Security system not initialized yet."

            elif action == "lock_jarvis":
                if self._biometric and self._biometric.is_setup_complete:
                    self._biometric.lock()
                    if self._dashboard:
                        self._dashboard._show_lock_screen()
                    return "JARVIS locked, Boss!"
                return "Security not set up yet. Pehle security setup karo."

            elif action == "change_pin":
                if self._biometric:
                    return await self._biometric.change_pin(
                        params.get("old_pin", ""),
                        params.get("new_pin", ""),
                    )
                return "Security system not available."

            # ── Screen Share ──
            elif action == "screen_share_on":
                return await self.screen_share.start()

            elif action == "screen_share_off":
                return await self.screen_share.stop()

            elif action == "screen_context":
                ctx = self.screen_share.get_screen_context()
                if ctx:
                    return f"Screen pe ye dikh raha hai: {ctx}"
                return await self.screen_share.capture_now()

            # ── GPS Tracking ──
            elif action == "track_device":
                if self._biometric:
                    return await self._biometric.get_device_location()
                return "Security system not initialized."

            elif action == "send_location":
                if self._biometric:
                    return await self._biometric.send_location_alert()
                return "Security system not initialized."

            # ── Phase 3: Omniscient Vision ──
            elif action == "ambient_vision_on":
                return await self.omniscient_vision.start_ambient()

            elif action == "ambient_vision_off":
                return await self.omniscient_vision.stop_ambient()

            elif action == "gesture_control_on":
                return await self.omniscient_vision.start_gesture_control()

            elif action == "gesture_control_off":
                return await self.omniscient_vision.stop_gesture_control()

            elif action == "remember_object":
                frame = None
                if self._dashboard and hasattr(self._dashboard, '_latest_frame'):
                    frame = self._dashboard._latest_frame
                return await self.omniscient_vision.remember_object(
                    object_name=params.get("object", ""),
                    location=params.get("location", ""),
                    frame=frame,
                )

            elif action == "find_object":
                return await self.omniscient_vision.find_object(
                    params.get("object", ""),
                )

            elif action == "list_objects":
                return await self.omniscient_vision.list_objects()

            elif action == "forget_object":
                return await self.omniscient_vision.forget_object(
                    params.get("object", ""),
                )

            elif action == "describe_scene":
                frame = None
                if self._dashboard and hasattr(self._dashboard, '_latest_frame'):
                    frame = self._dashboard._latest_frame
                return await self.omniscient_vision.describe_scene(frame=frame)

            elif action == "read_document":
                frame = None
                if self._dashboard and hasattr(self._dashboard, '_latest_frame'):
                    frame = self._dashboard._latest_frame
                return await self.omniscient_vision.read_document(frame=frame)

            elif action == "scan_receipt":
                frame = None
                if self._dashboard and hasattr(self._dashboard, '_latest_frame'):
                    frame = self._dashboard._latest_frame
                return await self.omniscient_vision.scan_receipt(frame=frame)

            elif action == "mood_summary":
                return await self.omniscient_vision.get_mood_summary()

            elif action == "awareness_status":
                status = self.omniscient_vision.get_awareness_status()
                lines = ["👁️ Awareness Status:"]
                lines.append(f"  Ambient: {'✅ ON' if status['ambient_active'] else '❌ OFF'}")
                lines.append(f"  Gestures: {'✅ ON' if status['gesture_enabled'] else '❌ OFF'}")
                lines.append(f"  Mood: {status['current_mood']}")
                lines.append(f"  Fatigue: {status['fatigue_level']}%")
                lines.append(f"  Stress: {status['stress_level']}%")
                lines.append(f"  People: {status['person_count']}")
                lines.append(f"  Objects tracked: {status['tracked_objects']}")
                return "\n".join(lines)

            # ── Phase 6: Folder Organizer ──
            elif action == "organize_folder":
                organizer = FolderOrganizer()
                return await organizer.organize_folder(params.get("path"))

            elif action == "analyze_folder":
                organizer = FolderOrganizer()
                return await organizer.analyze_folder(params.get("path"))

            # ── Phase 6: Clipboard History ──
            elif action == "clipboard_history":
                return await self.clipboard_manager.get_history(
                    int(params.get("count", 10))
                )

            elif action == "clipboard_paste":
                return await self.clipboard_manager.paste_item(
                    int(params.get("index", 0))
                )

            elif action == "clipboard_clear":
                return await self.clipboard_manager.clear_history()

            elif action == "clipboard_search":
                return await self.clipboard_manager.search_history(
                    params.get("query", "")
                )

            # ── Phase 6: OCR (uses vision model, no Tesseract needed) ──
            elif action == "ocr_screen":
                ocr = OCRReader()
                return await ocr.read_from_screen(ollama_client=self.ollama)

            elif action == "ocr_image":
                ocr = OCRReader()
                return await ocr.read_from_image(params.get("path", ""), ollama_client=self.ollama)

            # ── Phase 6: Voice Macros ──
            elif action == "create_macro":
                return await self.voice_macros.create_macro(
                    params.get("trigger", ""),
                    params.get("macro_action", ""),
                    params.get("macro_params", {}),
                )

            elif action == "delete_macro":
                return await self.voice_macros.delete_macro(
                    params.get("trigger", "")
                )

            elif action == "list_macros":
                return await self.voice_macros.list_macros()

            # ── Phase 6: Task Scheduler ──
            elif action == "schedule_task":
                return await self.task_scheduler.schedule_task(
                    command=params.get("command", ""),
                    time_str=params.get("time"),
                    repeat=params.get("repeat", "once"),
                    delay_minutes=params.get("delay_minutes"),
                )

            elif action == "cancel_task":
                return await self.task_scheduler.cancel_task(
                    int(params.get("index", 0)) - 1
                )

            elif action == "list_tasks":
                return await self.task_scheduler.list_tasks()

            # ── Phase 6: Email ──
            elif action == "send_email":
                return await EmailSender.send_email(
                    to_email=params.get("to_email", ""),
                    subject=params.get("subject", ""),
                    body=params.get("body", ""),
                )

            elif action == "compose_email":
                return await EmailSender.compose_and_send(
                    to_email=params.get("to_email", ""),
                    purpose=params.get("purpose", ""),
                    details=params.get("details", ""),
                    recipient_name=params.get("recipient_name", ""),
                    email_type=params.get("email_type", "general"),
                )

            # ── Phase 7: Presentation Maker ──
            elif action == "create_presentation":
                maker = PresentationMaker()
                return await maker.create_presentation(
                    ollama_client=self.ollama,
                    topic=params.get("topic", "Technology"),
                    num_slides=params.get("num_slides", 5),
                    theme=params.get("theme", "light")
                )

            # ── Phase 7: Web Builder ──
            elif action == "build_website":
                builder = WebBuilder()
                return await builder.build_website(
                    ollama_client=self.ollama,
                    description=params.get("description", ""),
                    website_type=params.get("website_type", "auto"),
                    color_scheme=params.get("color_scheme", "auto"),
                    font=params.get("font", "auto"),
                    tech_stack=params.get("tech_stack", "html_css_js"),
                    project_name=params.get("project_name"),
                    deploy=params.get("deploy", True),
                )

            elif action == "stop_web_server":
                builder = WebBuilder()
                return await builder.stop_server()

            elif action == "list_web_projects":
                builder = WebBuilder()
                return await builder.list_projects()

            elif action == "list_palettes":
                return WebBuilder.list_palettes()

            elif action == "list_website_types":
                return WebBuilder.list_website_types()

            elif action == "clone_website":
                builder = WebBuilder()
                return await builder.clone_website(
                    ollama_client=self.ollama,
                    url=params.get("url", ""),
                    project_name=params.get("project_name"),
                    deploy=params.get("deploy", True),
                )

            # ── Phase 7: AI Image Generation ──
            elif action == "generate_image":
                gen = AIMediaGenerator()
                return await gen.generate_image(
                    prompt=params.get("prompt", ""),
                    width=params.get("width", 1024),
                    height=params.get("height", 1024),
                    model=params.get("model", "flux"),
                )

            elif action == "generate_styled_image":
                gen = AIMediaGenerator()
                return await gen.generate_styled_image(
                    prompt=params.get("prompt", ""),
                    style=params.get("style", "realistic"),
                )

            elif action == "list_media":
                gen = AIMediaGenerator()
                return await gen.list_media()

            elif action == "list_image_styles":
                return AIMediaGenerator.list_styles()

            # ── Phase 4: Deep Learning Personality ──
            elif action == "emotion_summary":
                return await self.personality.get_daily_emotion_summary()

            elif action == "weekly_summary":
                return await self.personality.get_weekly_summary()

            elif action == "routine_summary":
                return self.personality.get_routine_summary()

            elif action == "predict_action":
                prediction = self.personality.predict_next_action()
                return prediction or "Abhi routine learn nahi hua hai, Boss."

            elif action == "learn_preference":
                key = params.get("key", "")
                value = params.get("value", "")
                if key and value:
                    return self.personality.learn_preference(key, value)
                return "Kya preference yaad rakhni hai? Key aur value batao."

            elif action == "list_preferences":
                return await self.personality.list_preferences()

            elif action == "save_memory":
                topic = params.get("topic", "User memory")
                content = params.get("content", "")
                importance = int(params.get("importance", 7))
                if content:
                    self.personality.save_episode(topic, content, importance)
                    return f"Memory palace mein save kar diya: {topic}"
                return "Kya yaad rakhna hai? Content batao."

            elif action == "recall_memory":
                query = params.get("query", "")
                if query:
                    return self.personality.recall_episode(query)
                return "Kya yaad karna hai? Query batao."

            elif action == "list_memories":
                return await self.personality.list_episodes(
                    count=int(params.get("count", 10))
                )

            elif action == "add_important_date":
                label = params.get("label", "")
                date = params.get("date", "")
                recurring = params.get("recurring", True)
                if label and date:
                    return self.personality.add_important_date(label, date, recurring)
                return "Label aur date batao. Example: Mummy ka birthday 15/03"

            elif action == "list_important_dates":
                return await self.personality.list_important_dates()

            elif action == "knowledge_query":
                topic = params.get("topic", "")
                if topic:
                    return await self.personality.query_knowledge(topic)
                return "Kaunsa topic hai? Batao."

            # ── Phase 5: Multi-Modal Communication ──
            elif action == "multi_app_launch":
                apps = params.get("apps", [])
                if apps:
                    return await self.multimodal.multi_app_launch(apps)
                return "Kaunse apps kholne hain? List batao."

            elif action == "open_and_split":
                text = params.get("text", "")
                if text:
                    return await self.multimodal.open_and_split(text)
                return "Kaunse apps split mein kholne hain?"

            elif action == "search_file":
                filename = params.get("filename", "")
                folder = params.get("folder", None)
                if filename:
                    return await self.multimodal.search_file(
                        filename, folder_hint=folder, open_file=True
                    )
                return "Kaunsi file dhundhni hai? Naam batao."

            elif action == "summarize_file":
                filename = params.get("filename", "")
                folder = params.get("folder", None)
                if filename:
                    return await self.multimodal.summarize_file(
                        filename, folder_hint=folder, ollama=self.ollama
                    )
                return "Kaunsi file ka summary chahiye?"

            elif action == "set_personality_mode":
                mode = params.get("mode", "friendly")
                return self.multimodal.set_personality_mode(mode)

            elif action == "whisper_mode":
                return self.multimodal.toggle_whisper_mode()

            elif action == "auto_reply_on":
                msg = params.get("message", None)
                return self.multimodal.set_auto_reply(True, msg)

            elif action == "auto_reply_off":
                return self.multimodal.set_auto_reply(False)

            elif action == "translate":
                text = params.get("text", "")
                lang = params.get("language", "English")
                if text:
                    return await self.multimodal.translate_text(
                        text, lang, ollama=self.ollama
                    )
                return "Kya translate karna hai? Text aur language batao."

            elif action == "multimodal_status":
                status = self.multimodal.get_status()
                lines = ["🌐 Multi-Modal Status:"]
                lines.append(f"  Mode: {status['personality_mode']}")
                lines.append(f"  Whisper: {'ON' if status['whisper_mode'] else 'OFF'}")
                lines.append(f"  Auto-reply: {'ON' if status['auto_reply'] else 'OFF'}")
                if status['auto_reply']:
                    lines.append(f"  Message: {status['auto_reply_msg']}")
                return '\n'.join(lines)

            # ── Phase 5: Communication Hub ──
            elif action == "unified_inbox":
                return await self.unified_inbox.get_unified_inbox()

            elif action == "check_email":
                emails = await self.unified_inbox.fetch_emails(
                    count=int(params.get("count", 10))
                )
                if not emails:
                    return "Email not configured ya koi new email nahi hai."
                lines = [f"📧 Recent Emails ({len(emails)}):"]
                for i, em in enumerate(emails[-5:], 1):
                    sender = em['from'].split('<')[0].strip()[:25]
                    lines.append(f"  {i}. [{sender}] {em['subject'][:50]}")
                return '\n'.join(lines)

            elif action == "schedule_meeting":
                return self.meeting_scheduler.schedule_meeting(
                    title=params.get("title", "Meeting"),
                    date_str=params.get("date", "today"),
                    time_str=params.get("time", "15:00"),
                    duration=int(params.get("duration", 60)),
                    attendees=params.get("attendees", ""),
                    notes=params.get("notes", ""),
                )

            elif action == "list_meetings":
                return await self.meeting_scheduler.list_meetings()

            elif action == "cancel_meeting":
                mid = int(params.get("id", 0))
                if mid:
                    return self.meeting_scheduler.cancel_meeting(mid)
                return "Meeting ID batao cancel karne ke liye."

            elif action == "next_meeting":
                result = await self.meeting_scheduler.get_next_meeting()
                return result or "Koi upcoming meeting nahi hai."

            elif action == "add_smart_device":
                return self.smart_home.add_device(
                    name=params.get("name", ""),
                    device_type=params.get("type", "light"),
                    ip=params.get("ip", ""),
                    port=int(params.get("port", 80)),
                )

            elif action == "control_device":
                return await self.smart_home.control_device(
                    name=params.get("name", ""),
                    action=params.get("device_action", "on"),
                )

            elif action == "list_devices":
                return await self.smart_home.list_devices()

            elif action == "remove_device":
                return self.smart_home.remove_device(params.get("name", ""))

            elif action == "start_companion_server":
                if self.companion_server:
                    ip = self.companion_server._get_lan_ip()
                    return (
                        f"📱 Companion server already running!\n"
                        f"   URL: http://{ip}:8765\n"
                        f"   WebSocket: ws://{ip}:8765/ws"
                    )
                return "Companion server not available."

            # ── Phase 6: Proactive Intelligence ──

            # Health Monitor
            elif action == "log_water":
                glasses = int(params.get("glasses", 1))
                return self.health_monitor.log_water(glasses)

            elif action == "water_status":
                return self.health_monitor.get_water_status()

            elif action == "log_break":
                minutes = int(params.get("minutes", 5))
                return self.health_monitor.log_break(minutes)

            elif action == "health_summary":
                return self.health_monitor.get_daily_summary()

            elif action == "health_settings":
                return self.health_monitor.update_settings(
                    water_min=params.get("water_min"),
                    break_min=params.get("break_min"),
                    eye_min=params.get("eye_min"),
                )

            # Smart Research
            elif action == "interview_prep":
                company = params.get("company", "")
                role = params.get("role", "SDE")
                if company:
                    self.smart_research.set_ollama(self.ollama)
                    self.smart_research.set_live_search(self.live_search if hasattr(self, 'live_search') else None)
                    return await self.smart_research.interview_prep(company, role)
                return "Company name batao interview prep ke liye."

            elif action == "start_quiz":
                topic = params.get("topic", "")
                if topic:
                    self.smart_research.set_ollama(self.ollama)
                    return await self.smart_research.start_quiz(
                        topic,
                        difficulty=params.get("difficulty", "medium"),
                        num_questions=int(params.get("questions", 5)),
                    )
                return "Quiz topic batao!"

            elif action == "answer_quiz":
                answer = params.get("answer", "")
                return await self.smart_research.answer_quiz(answer)

            elif action == "quiz_scores":
                topic = params.get("topic", None)
                return self.smart_research.get_quiz_scores(topic)

            elif action == "morning_digest":
                self.smart_research.set_ollama(self.ollama)
                self.smart_research.set_live_search(self.live_search if hasattr(self, 'live_search') else None)
                topics = params.get("topics", None)
                if isinstance(topics, str):
                    topics = [t.strip() for t in topics.split(",")]
                return await self.smart_research.morning_digest(topics)

            elif action == "code_review":
                file_path = params.get("path", "")
                if file_path:
                    self.smart_research.set_ollama(self.ollama)
                    return await self.smart_research.code_review(file_path)
                return "File path batao review ke liye."

            # Context-Aware Actions
            elif action == "toggle_auto_save":
                enabled = params.get("enabled")
                if enabled is not None:
                    enabled = str(enabled).lower() in ('true', '1', 'on', 'yes')
                return self.context_actions.toggle_auto_save(enabled)

            elif action == "enable_dnd":
                duration = int(params.get("duration", 60))
                reason = params.get("reason", "Focus")
                return self.context_actions.enable_dnd(duration, reason)

            elif action == "disable_dnd":
                return self.context_actions.disable_dnd()

            elif action == "dnd_status":
                return self.context_actions.get_dnd_status()

            elif action == "start_focus":
                duration = int(params.get("duration", 25))
                task = params.get("task", "Work")
                return self.context_actions.start_focus(duration, task)

            elif action == "end_focus":
                return self.context_actions.end_focus()

            elif action == "suggest_apps":
                return self.context_actions.suggest_apps()

            elif action == "context_status":
                return self.context_actions.get_summary()

            # Finance Tracker
            elif action == "add_expense":
                amount = float(params.get("amount", 0))
                desc = params.get("description", "")
                category = params.get("category", "other")
                if amount > 0:
                    return self.finance_tracker.add_expense(amount, desc, category)
                return "Amount batao kharcha add karne ke liye."

            elif action == "add_income":
                amount = float(params.get("amount", 0))
                source = params.get("source", "")
                if amount > 0:
                    return self.finance_tracker.add_income(amount, source)
                return "Amount batao income add karne ke liye."

            elif action == "today_expenses":
                return self.finance_tracker.get_today_expenses()

            elif action == "weekly_expenses":
                return self.finance_tracker.get_weekly_summary()

            elif action == "monthly_expenses":
                return self.finance_tracker.get_monthly_summary()

            elif action == "set_budget":
                amount = float(params.get("amount", 0))
                if amount > 0:
                    return self.finance_tracker.set_budget(amount)
                return "Budget amount batao."

            elif action == "add_bill":
                return self.finance_tracker.add_bill_reminder(
                    name=params.get("name", ""),
                    amount=float(params.get("amount", 0)),
                    due_date=params.get("due_date", ""),
                    recurring=params.get("recurring", True),
                )

            elif action == "list_bills":
                return self.finance_tracker.list_bills()

            elif action == "pay_bill":
                name = params.get("name", "")
                return self.finance_tracker.mark_bill_paid(name=name)

            elif action == "finance_status":
                status = self.finance_tracker.get_status()
                bills = self.finance_tracker.check_pending_bills()
                lines = [
                    f"💰 Finance Status:",
                    f"  Monthly expense: ₹{status['monthly_expense']:.0f}",
                    f"  Budget: ₹{status['budget']:.0f}" if status['budget'] else "  Budget: Not set",
                    f"  Total entries: {status['total_entries']}",
                ]
                if bills:
                    lines.append("\n📄 Pending Bills:")
                    for b in bills:
                        lines.append(f"  {b['message']}")
                return '\n'.join(lines)

            # ── Phase 7: Creative Engine ──

            # Instagram Creator
            elif action == "create_reel":
                topic = params.get("topic", "")
                style = params.get("style", "tech")
                if topic and self.ollama:
                    self.instagram_creator.set_ollama(self.ollama)
                    return await self.instagram_creator.generate_reel_script(topic, style=style)
                elif topic:
                    slides = [s.strip() for s in topic.split("|") if s.strip()]
                    if len(slides) >= 2:
                        return self.instagram_creator.create_text_reel(slides, style=style)
                return "Reel ka topic batao, Boss."

            elif action == "create_carousel":
                topic = params.get("topic", "")
                style = params.get("style", "tech")
                if topic:
                    slides = [s.strip() for s in topic.split("|") if s.strip()]
                    if len(slides) >= 2:
                        return self.instagram_creator.create_carousel(slides, style=style)
                    elif self.ollama:
                        self.instagram_creator.set_ollama(self.ollama)
                        return await self.instagram_creator.generate_reel_script(topic, style=style)
                return "Carousel slides batao (pipe | se separate karo)."

            elif action == "generate_caption":
                topic = params.get("topic", "")
                niche = params.get("niche", "tech")
                if topic and self.ollama:
                    self.instagram_creator.set_ollama(self.ollama)
                    return await self.instagram_creator.generate_caption(topic, niche=niche)
                return "Caption ka topic batao."

            elif action == "get_hashtags":
                niche = params.get("niche", "tech")
                return self.instagram_creator.get_hashtags(niche)

            elif action == "instagram_status":
                return self.instagram_creator.get_status()

            # Mouse Control
            elif action == "mouse_move":
                x = int(params.get("x", 0))
                y = int(params.get("y", 0))
                return self.mouse_controller.move_to(x, y)

            elif action == "mouse_move_relative":
                dx = int(params.get("dx", 0))
                dy = int(params.get("dy", 0))
                return self.mouse_controller.move_relative(dx, dy)

            elif action == "mouse_move_region":
                region = params.get("region", "center")
                return self.mouse_controller.move_to_region(region)

            elif action == "mouse_click":
                x = params.get("x")
                y = params.get("y")
                button = params.get("button", "left")
                clicks = int(params.get("clicks", 1))
                x = int(x) if x else None
                y = int(y) if y else None
                return self.mouse_controller.click(x, y, button, clicks)

            elif action == "mouse_double_click":
                return self.mouse_controller.double_click()

            elif action == "mouse_right_click":
                return self.mouse_controller.right_click()

            elif action == "mouse_scroll":
                amount = int(params.get("amount", 3))
                direction = params.get("direction", "down")
                return self.mouse_controller.scroll(amount, direction)

            elif action == "mouse_drag":
                x = int(params.get("x", 0))
                y = int(params.get("y", 0))
                return self.mouse_controller.drag_to(x, y)

            elif action == "mouse_position":
                return self.mouse_controller.get_position()

            elif action == "screen_info":
                return self.mouse_controller.get_screen_info()

            # Creative Engine
            elif action == "create_thumbnail":
                title = params.get("title", "")
                subtitle = params.get("subtitle", "")
                style = params.get("style", "youtube")
                emoji_str = params.get("emoji", "🚀")
                if title:
                    return self.creative_engine.create_thumbnail(title, subtitle, style, emoji_str)
                return "Thumbnail ka title batao."

            elif action == "create_social_post":
                text = params.get("text", "")
                platform = params.get("platform", "instagram")
                if text:
                    return self.creative_engine.create_social_post(text, platform)
                return "Post ka text batao."

            elif action == "remove_bg":
                path = params.get("path", "")
                if path:
                    return self.creative_engine.remove_background(path)
                return "Image path batao background remove karne ke liye."

            elif action == "apply_filter":
                path = params.get("path", "")
                filter_name = params.get("filter", "blur")
                if path:
                    return self.creative_engine.apply_filter(path, filter_name)
                return "Image path batao."

            elif action == "resize_image":
                path = params.get("path", "")
                w = int(params.get("width", 800))
                h = int(params.get("height", 600))
                if path:
                    return self.creative_engine.resize_image(path, w, h)
                return "Image path aur size batao."

            elif action == "creative_status":
                return self.creative_engine.get_status()

            # ── Chrome Tabs ──
            elif action == "open_chrome_tabs":
                count = int(params.get("count", 1))
                urls = params.get("urls")
                if isinstance(urls, str):
                    urls = [u.strip() for u in urls.split(",") if u.strip()]
                return await dc.open_chrome_tabs(count=count, urls=urls)

            # ── Phase 8: Autonomous Agent Mode ──

            elif action == "agent_task":
                task_desc = params.get("task", "")
                if task_desc:
                    self.autonomous_agent.set_ollama(self.ollama)
                    self.autonomous_agent.set_action_callback(self._execute_action)
                    self.autonomous_agent.set_speak_callback(self._speak)
                    return await self.autonomous_agent.execute_task(task_desc)
                return "Task description batao, Boss."

            elif action == "create_pipeline":
                name = params.get("name", "")
                description = params.get("description", "")
                if name and description:
                    self.autonomous_agent.set_ollama(self.ollama)
                    return await self.autonomous_agent.create_pipeline_from_description(name, description)
                return "Pipeline ka name aur description batao."

            elif action == "run_pipeline":
                name = params.get("name", "")
                if name:
                    self.autonomous_agent.set_ollama(self.ollama)
                    self.autonomous_agent.set_action_callback(self._execute_action)
                    self.autonomous_agent.set_speak_callback(self._speak)
                    return await self.autonomous_agent.run_pipeline(name)
                return "Pipeline ka name batao."

            elif action == "list_pipelines":
                return self.autonomous_agent.list_pipelines()

            elif action == "delete_pipeline":
                name = params.get("name", "")
                if name:
                    return self.autonomous_agent.delete_pipeline(name)
                return "Pipeline ka name batao."

            elif action == "browse_and_extract":
                url = params.get("url", "")
                task_desc = params.get("task", "extract info")
                if url:
                    self.autonomous_agent.set_ollama(self.ollama)
                    return await self.autonomous_agent.browse_and_extract(url, task_desc)
                return "URL batao."

            elif action == "task_history":
                count = int(params.get("count", 5))
                return self.autonomous_agent.get_task_history(count)

            elif action == "agent_status":
                return self.autonomous_agent.get_status()

            elif action == "keyboard_shortcut":
                keys = params.get("keys", "")
                if keys:
                    return self.autonomous_agent._execute_keyboard_shortcut(keys)
                return "Shortcut keys batao (e.g. ctrl+c)."

            elif action == "run_shell_command":
                command = params.get("command", "")
                if command:
                    return self.autonomous_agent._execute_shell_command(command)
                return "Command batao."

            # ── Self-Improvement Engine ──

            elif action == "read_code":
                path = params.get("path", "")
                if path:
                    return self.self_improver.read_file(path)
                return "File path batao."

            elif action == "list_code_files":
                directory = params.get("directory", "")
                return self.self_improver.list_files(directory)

            elif action == "edit_code":
                path = params.get("path", "")
                instruction = params.get("instruction", "")
                if path and instruction:
                    self.self_improver.set_ollama(self.ollama)
                    self.self_improver.set_speak(self._speak)
                    return await self.self_improver.edit_code(path, instruction)
                return "File path aur instruction batao."

            elif action == "edit_code_section":
                path = params.get("path", "")
                instruction = params.get("instruction", "")
                start = int(params.get("start_line", 1))
                end = int(params.get("end_line", 50))
                if path and instruction:
                    self.self_improver.set_ollama(self.ollama)
                    self.self_improver.set_speak(self._speak)
                    return await self.self_improver.edit_code_section(path, instruction, start, end)
                return "File path, instruction, aur line range batao."

            elif action == "confirm_edit":
                return await self.self_improver.confirm_edit()

            elif action == "cancel_edit":
                return self.self_improver.cancel_edit()

            elif action == "add_feature":
                path = params.get("path", "")
                feature = params.get("feature", "")
                if path and feature:
                    self.self_improver.set_ollama(self.ollama)
                    self.self_improver.set_speak(self._speak)
                    return await self.self_improver.add_feature(path, feature)
                return "File path aur feature description batao."

            elif action == "revert_code":
                return self.self_improver.revert_last_edit()

            elif action == "list_backups":
                return self.self_improver.list_backups()

            elif action == "code_edit_history":
                count = int(params.get("count", 10))
                return self.self_improver.get_edit_history(count)

            elif action == "self_improve_status":
                return self.self_improver.get_status()

            # ── Phase 9: Spatial Computing ──

            elif action == "analyze_scene":
                query = params.get("query", "What objects are in this room?")
                frame = self._get_camera_frame()
                if frame is not None:
                    self.spatial.set_ollama(self.ollama)
                    return await self.spatial.analyze_scene(frame, query)
                return "Camera frame nahi mila. Camera on hai?"

            elif action == "map_room":
                room_name = params.get("room_name", "default")
                frame = self._get_camera_frame()
                if frame is not None:
                    self.spatial.set_ollama(self.ollama)
                    return await self.spatial.map_room(frame, room_name)
                return "Camera frame nahi mila."

            elif action == "get_room_map":
                room_name = params.get("room_name", "")
                return self.spatial.get_room_map(room_name)

            elif action == "estimate_distance":
                frame = self._get_camera_frame()
                if frame is not None:
                    return self.spatial.get_distance_report(frame)
                return "Camera frame nahi mila."

            elif action == "detect_pointing":
                frame = self._get_camera_frame()
                if frame is not None:
                    return self.spatial.get_pointing_report(frame)
                return "Camera frame nahi mila."

            elif action == "body_pose":
                frame = self._get_camera_frame()
                if frame is not None:
                    return self.spatial.get_body_report(frame)
                return "Camera frame nahi mila."

            elif action == "start_ar":
                self.spatial.start_ar_mode()
                result = self.ar_window.start()
                return result

            elif action == "stop_ar":
                self.ar_window.stop()
                return self.spatial.stop_ar_mode()

            elif action == "remember_object":
                name = params.get("name", "")
                location = params.get("location", "")
                if name:
                    frame = self._get_camera_frame()
                    if frame is not None:
                        return await self.spatial.remember_object(frame, name, location)
                    return "Camera frame nahi mila."
                return "Object ka name batao."

            elif action == "find_object":
                name = params.get("name", "")
                if name:
                    return self.spatial.find_object(name)
                return "Kya dhundna hai batao."

            elif action == "list_remembered_objects":
                return self.spatial.list_objects()

            elif action == "read_camera_text":
                frame = self._get_camera_frame()
                if frame is not None:
                    self.spatial.set_ollama(self.ollama)
                    return await self.spatial.read_text_from_camera(frame)
                return "Camera frame nahi mila."

            elif action == "spatial_snapshot":
                frame = self._get_camera_frame()
                if frame is not None:
                    return await self.spatial.spatial_snapshot(frame)
                return "Camera frame nahi mila."

            elif action == "spatial_status":
                return self.spatial.get_status()

            # ═══════════════════════════════════════
            # ── PHASE 10: SINGULARITY ACTIONS ──
            # ═══════════════════════════════════════
            elif action == "reflect":
                return self.singularity.reflect()

            elif action == "dream_mode":
                return await self.singularity.enter_dream_mode()

            elif action == "dream_report":
                return self.singularity.get_dream_report()

            elif action == "predict_need":
                return self.singularity.predict_need()

            elif action == "daily_journal":
                return self.singularity.write_daily_journal()

            elif action == "singularity_status":
                return self.singularity.get_status()

            elif action == "ethical_check":
                text = params.get("text", params.get("query", ""))
                result = self.singularity.ethical_check(text)
                return result["reason"] if not result["safe"] else "✅ Ye command safe hai, Boss."

            elif action == "open_ar_window":
                self.spatial.start_ar_mode()
                return self.ar_window.start()

            # ═══════════════════════════════════════
            # ── PHASE 12: EMOTION AI & WELLNESS ──
            # ═══════════════════════════════════════
            elif action == "detect_emotion":
                frame = self._get_camera_frame()
                if frame is not None:
                    result = self.emotion_ai.detect_emotion(frame)
                    return f"{result['icon']} Current mood: {result['emotion'].upper()} ({result['confidence']*100:.0f}% confidence)"
                return "Camera frame nahi mila. Camera on karo pehle."

            elif action == "mood_summary":
                date = params.get("date", None)
                return self.emotion_ai.get_mood_summary(date)

            elif action == "health_report":
                return self.emotion_ai.get_health_report()

            elif action == "check_posture":
                frame = self._get_camera_frame()
                if frame is not None:
                    result = self.emotion_ai.check_posture(frame)
                    score = result['score']
                    status = result['status']
                    msg = f"🧘 Posture Score: {score}/100 ({status.upper()})"
                    if result['alert']:
                        msg += f"\n⚠️ {result['alert']}"
                    return msg
                return "Camera frame nahi mila."

            elif action == "check_burnout":
                result = self.emotion_ai.check_burnout_risk()
                return f"🔥 Burnout Risk: {result['risk']}% ({result['level']})\n💡 {result['suggestion']}"

            elif action == "log_break":
                return self.emotion_ai.log_break()

            elif action == "screen_time":
                result = self.emotion_ai.check_screen_time()
                msg = f"🖥 Screen Time: {result['hours']} hours\n⏸ Since break: {result['minutes_since_break']} min\n☕ Breaks today: {result['breaks_today']}"
                if result['alert']:
                    msg += f"\n⚠️ {result['alert']}"
                return msg

            # ═══════════════════════════════════════
            # ── PHASE 13: JARVIS OS ACTIONS ──
            # ═══════════════════════════════════════
            elif action == "start_hud":
                self.hud = HUDOverlay(jarvis=self)
                return self.hud.start()

            elif action == "stop_hud":
                return self.hud.stop()

            elif action == "toggle_hud":
                self.hud.toggle()
                return "HUD toggled!"

            elif action == "start_focus":
                duration = int(params.get("duration", params.get("minutes", 0)))
                return self.focus_mode.start(duration_min=duration)

            elif action == "stop_focus":
                return self.focus_mode.stop()

            elif action == "focus_status":
                return self.focus_mode.get_status()

            elif action == "start_pomodoro":
                work = int(params.get("work", 25))
                rest = int(params.get("break", 5))
                return self.focus_mode.start_pomodoro(work, rest)

            elif action == "save_layout":
                name = params.get("name", "default")
                return self.window_manager.save_layout(name)

            elif action == "restore_layout":
                name = params.get("name", "default")
                return self.window_manager.restore_layout(name)

            elif action == "list_layouts":
                return self.window_manager.list_layouts()

            elif action == "delete_layout":
                name = params.get("name", "")
                return self.window_manager.delete_layout(name)

            elif action == "app_usage":
                return self.productivity.get_app_usage()

            elif action == "productivity_score":
                return self.productivity.get_productivity_score()

            elif action == "daily_summary":
                return self.productivity.get_daily_summary()

            elif action == "search_files":
                query = params.get("query", params.get("name", ""))
                path = params.get("path", None)
                return self.file_intel.search_files(query, path)

            elif action == "find_duplicates":
                path = params.get("path", os.path.expanduser("~/Desktop"))
                return self.file_intel.find_duplicates(path)

            elif action == "folder_sizes":
                path = params.get("path", os.path.expanduser("~"))
                return self.file_intel.folder_sizes(path)

            elif action == "encrypt_file":
                filepath = params.get("path", params.get("file", ""))
                password = params.get("password", "jarvis")
                return self.file_intel.encrypt_file(filepath, password)

            # ═══════════════════════════════════════
            # ── PHASE 14: CODING COPILOT ACTIONS ──
            # ═══════════════════════════════════════
            elif action == "read_file":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.read_file(filepath)

            elif action == "find_bugs":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "bugs")

            elif action == "explain_code":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "explain")

            elif action == "optimize_code":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "optimize")

            elif action == "generate_tests":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "tests")

            elif action == "generate_docs":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "docs")

            elif action == "code_review":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "review")

            elif action == "security_scan":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.analyze_code(filepath, "security")

            elif action == "rate_code":
                filepath = params.get("path", params.get("file", ""))
                return self.coding.rate_code(filepath)

            elif action == "git_status":
                path = params.get("path", None)
                return self.coding.git_status(path)

            elif action == "git_commit":
                message = params.get("message", "update")
                path = params.get("path", None)
                return self.coding.git_commit(message, path)

            elif action == "git_push":
                path = params.get("path", None)
                return self.coding.git_push(path)

            elif action == "git_pull":
                path = params.get("path", None)
                return self.coding.git_pull(path)

            elif action == "git_log":
                count = int(params.get("count", 5))
                path = params.get("path", None)
                return self.coding.git_log(count, path)

            elif action == "git_branch":
                name = params.get("name", params.get("branch", None))
                path = params.get("path", None)
                return self.coding.git_branch(name, path)

            elif action == "git_stash":
                return self.coding.git_stash(params.get("path", None))

            elif action == "git_diff":
                return self.coding.git_diff(params.get("path", None))

            elif action == "scaffold_project":
                ptype = params.get("type", params.get("framework", "python"))
                name = params.get("name", "my-project")
                return self.coding.scaffold_project(ptype, name)

            elif action == "run_project":
                path = params.get("path", None)
                return self.coding.run_project(path)

            elif action == "generate_dockerfile":
                path = params.get("path", None)
                return self.coding.generate_dockerfile(path)

            elif action == "generate_readme":
                path = params.get("path", None)
                return self.coding.generate_readme(path)

            elif action == "project_info":
                path = params.get("path", None)
                return self.coding.project_info(path)

            # ═══════════════════════════════════════
            # ── PHASE 15: JARVIS FINAL ACTIONS ──
            # ═══════════════════════════════════════

            # Vision
            elif action == "scan_qr":
                if hasattr(self, '_dashboard') and self._dashboard:
                    frame = self._dashboard._get_camera_frame()
                    if frame is not None:
                        return self.vision_master.scan_qr(frame)
                return "Camera frame nahi mila. Dashboard se run karo."

            elif action == "scan_barcode":
                if hasattr(self, '_dashboard') and self._dashboard:
                    frame = self._dashboard._get_camera_frame()
                    if frame is not None:
                        return self.vision_master.scan_barcode(frame)
                return "Camera frame nahi mila."

            elif action == "scan_document":
                if hasattr(self, '_dashboard') and self._dashboard:
                    frame = self._dashboard._get_camera_frame()
                    if frame is not None:
                        return self.vision_master.scan_document(frame)
                return "Camera frame nahi mila."

            elif action == "scan_receipt":
                if hasattr(self, '_dashboard') and self._dashboard:
                    frame = self._dashboard._get_camera_frame()
                    if frame is not None:
                        return self.vision_master.scan_receipt(frame)
                return "Camera frame nahi mila."

            elif action == "scan_business_card":
                if hasattr(self, '_dashboard') and self._dashboard:
                    frame = self._dashboard._get_camera_frame()
                    if frame is not None:
                        return self.vision_master.scan_business_card(frame)
                return "Camera frame nahi mila."

            # System Intelligence
            elif action == "storage_cleanup":
                return self.sys_intel.storage_cleanup()

            elif action == "clean_temp":
                return self.sys_intel.clean_temp()

            elif action == "startup_optimize":
                return self.sys_intel.startup_optimize()

            elif action == "network_diagnostics":
                return self.sys_intel.network_diagnostics()

            elif action == "battery_info":
                return self.sys_intel.battery_info()

            elif action == "error_logs":
                return self.sys_intel.error_log_analysis()

            elif action == "disk_health":
                return self.sys_intel.disk_health()

            # Social Intelligence
            elif action == "save_contact":
                return self.social.save_contact(
                    name=params.get("name", ""),
                    phone=params.get("phone", ""),
                    email=params.get("email", ""),
                    notes=params.get("notes", ""),
                )

            elif action == "find_contact":
                return self.social.find_contact(params.get("query", params.get("name", "")))

            elif action == "draft_email":
                return self.social.draft_email(
                    tone=params.get("tone", "formal"),
                    subject=params.get("subject", ""),
                    details=params.get("details", ""),
                )

            elif action == "smart_reply":
                return self.social.smart_reply(
                    message=params.get("message", ""),
                    tone=params.get("tone", "polite"),
                )

            elif action == "generate_caption":
                return self.social.generate_caption(
                    context=params.get("context", params.get("description", "")),
                    platform=params.get("platform", "instagram"),
                )

            elif action == "meeting_summary":
                return self.social.meeting_summary(params.get("notes", ""))

            # Conversation Engine
            elif action == "tell_story":
                return self.convo_engine.generate_story(params.get("theme", ""))

            elif action == "tell_joke":
                return self.convo_engine.generate_joke(params.get("context", ""))

            elif action == "personality_info":
                return self.convo_engine.get_personality_info()

            # ═══════════════════════════════════════
            # ── PROJECT PRESENTATION ──
            # ═══════════════════════════════════════
            elif action == "project_presentation":
                project = params.get("project", params.get("folder", params.get("name", "")))
                slides = int(params.get("slides", 10))
                theme = params.get("theme", "dark")
                return await self.presentation.create_project_presentation(
                    self.ollama, project, slides, theme
                )

            # ═══════════════════════════════════════
            # ── PDF MASTER ACTIONS ──
            # ═══════════════════════════════════════
            elif action == "merge_pdf":
                files = params.get("files", [])
                if isinstance(files, str):
                    files = [f.strip() for f in files.split(",")]
                return self.pdf.merge_pdf(files)

            elif action == "split_pdf":
                return self.pdf.split_pdf(
                    params.get("file", params.get("path", "")),
                    params.get("pages", "all"),
                )

            elif action == "extract_pages":
                return self.pdf.extract_pages(
                    params.get("file", ""), params.get("pages", "1"),
                )

            elif action == "delete_pages":
                return self.pdf.delete_pages(
                    params.get("file", ""), params.get("pages", "1"),
                )

            elif action == "rearrange_pages":
                return self.pdf.rearrange_pages(
                    params.get("file", ""), params.get("order", "1,2,3"),
                )

            elif action == "compress_pdf":
                return self.pdf.compress_pdf(params.get("file", params.get("path", "")))

            elif action == "rotate_pdf":
                return self.pdf.rotate_pdf(
                    params.get("file", ""), int(params.get("degrees", 90)),
                )

            elif action == "lock_pdf":
                return self.pdf.lock_pdf(
                    params.get("file", ""), params.get("password", "jarvis"),
                )

            elif action == "unlock_pdf":
                return self.pdf.unlock_pdf(
                    params.get("file", ""), params.get("password", ""),
                )

            elif action == "add_watermark":
                return self.pdf.add_watermark(
                    params.get("file", ""), params.get("text", "CONFIDENTIAL"),
                )

            elif action == "add_page_numbers":
                return self.pdf.add_page_numbers(params.get("file", ""))

            elif action == "grayscale_pdf":
                return self.pdf.grayscale_pdf(params.get("file", ""))

            elif action == "pdf_to_word" or action == "pdf_to_docx":
                return self.pdf.pdf_to_word(params.get("file", ""))

            elif action == "word_to_pdf" or action == "docx_to_pdf":
                return self.pdf.word_to_pdf(params.get("file", ""))

            elif action == "pdf_to_excel":
                return self.pdf.pdf_to_excel(params.get("file", ""))

            elif action == "excel_to_pdf":
                return self.pdf.excel_to_pdf(params.get("file", ""))

            elif action == "pdf_to_ppt":
                return self.pdf.pdf_to_ppt(params.get("file", ""))

            elif action == "ppt_to_pdf" or action == "pptx_to_pdf":
                return self.pdf.ppt_to_pdf(params.get("file", ""))

            elif action == "pdf_to_jpg":
                return self.pdf.pdf_to_jpg(params.get("file", ""))

            elif action == "pdf_to_png":
                return self.pdf.pdf_to_png(params.get("file", ""))

            elif action == "jpg_to_pdf" or action == "png_to_pdf" or action == "image_to_pdf":
                files = params.get("files", params.get("file", ""))
                if isinstance(files, str):
                    files = [files]
                return self.pdf.images_to_pdf(files)

            elif action == "html_to_pdf":
                return self.pdf.html_to_pdf(params.get("file", ""))

            elif action == "txt_to_pdf":
                return self.pdf.txt_to_pdf(params.get("file", ""))

            elif action == "url_to_pdf":
                return self.pdf.url_to_pdf(params.get("url", params.get("file", "")))

            elif action == "extract_text":
                return self.pdf.extract_text(params.get("file", ""))

            elif action == "extract_images":
                return self.pdf.extract_images(params.get("file", ""))

            elif action == "pdf_metadata" or action == "get_metadata":
                return self.pdf.get_metadata(params.get("file", ""))

            elif action == "edit_metadata":
                return self.pdf.edit_metadata(
                    params.get("file", ""),
                    title=params.get("title", ""),
                    author=params.get("author", ""),
                )

            elif action == "remove_metadata":
                return self.pdf.remove_metadata(params.get("file", ""))

            elif action == "repair_pdf":
                return self.pdf.repair_pdf(params.get("file", ""))

            elif action == "pdf_to_svg":
                return self.pdf.pdf_to_svg(params.get("file", ""))

            elif action == "pdf_to_gif":
                return self.pdf.pdf_to_gif(params.get("file", ""))

            else:
                return f"Action '{action}' abhi recognized nahi hai, Boss."

        except Exception as e:
            logger.error(f"Action execution error: {e}")
            return f"'{action}' karne mein error aaya, Boss: {str(e)}"

    # ── Shutdown ───────────────────────────────────────────────
    async def shutdown(self):
        """Graceful shutdown."""
        self._running = False
        logger.info("JARVIS shutting down...")

        # Cleanup
        if self.tts:
            self.tts.cleanup_temp()
        if self.memory:
            stats = self.memory.get_stats()
            logger.info(f"Session stats: {stats}")
            self.memory.close()
        if self.ollama:
            await self.ollama.close()
        if self.telegram_bot:
            await self.telegram_bot.stop()
        if self.screen_analyzer:
            await self.screen_analyzer.close()

        action_logger.info("JARVIS session ended")
        logger.info("JARVIS offline. Goodbye!")


# ── Entry Point ────────────────────────────────────────────────
async def main():
    install_global_handler()
    jarvis = JarvisAssistant()

    # Handle Ctrl+C gracefully
    loop = asyncio.get_event_loop()

    def _signal_handler():
        print("\n\nShutting down JARVIS...")
        asyncio.ensure_future(jarvis.shutdown())

    try:
        loop.add_signal_handler(signal.SIGINT, _signal_handler)
    except NotImplementedError:
        # Windows doesn't support add_signal_handler
        pass

    try:
        await jarvis.run()
    except KeyboardInterrupt:
        pass
    finally:
        await jarvis.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nJARVIS offline. Goodbye!")
