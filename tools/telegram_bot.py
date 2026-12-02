"""
JARVIS GOAT — Phase 11: Telegram Anywhere
Full remote control of JARVIS from Telegram.
Works on mobile data — no WiFi/LAN needed.

Commands:
  /start        — Welcome message
  /status       — Full system status
  /screenshot   — Take & send screenshot
  /camera       — Take & send webcam photo
  /lock         — Lock JARVIS
  /unlock PIN   — Unlock with PIN
  /shell CMD    — Execute shell command (safe)
  /files PATH   — List files in directory
  /download PATH— Send file from laptop
  /volume N     — Set volume (0-100)
  /apps         — List running apps
  /kill APP     — Kill an app
  /history      — Last 10 conversations
  /reflect      — JARVIS self-reflection
  /dream        — Trigger dream mode
  Any text      — Processed as JARVIS command

Compatible with python-telegram-bot v13.x
"""

import asyncio
import os
import io
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Callable, Awaitable, Optional
from threading import Thread

from utils.logger import logger

try:
    from telegram import Update, Bot
    from telegram.ext import (
        Updater,
        CommandHandler,
        MessageHandler,
        CallbackContext,
        Filters,
    )
    _TELEGRAM_AVAILABLE = True
except ImportError:
    _TELEGRAM_AVAILABLE = False
    logger.warning("python-telegram-bot not installed. Run: pip install python-telegram-bot==13.15")

try:
    import cv2
    _CV2 = True
except ImportError:
    _CV2 = False

try:
    from PIL import ImageGrab
    _PIL = True
except ImportError:
    _PIL = False

# Shell commands that are NEVER allowed remotely
SHELL_BLACKLIST = [
    "format", "rd /s", "del /s", "rm -rf", "diskpart",
    "reg delete", "cipher", "bcdedit", "net user",
    "shutdown", "restart", "taskkill /f /im explorer",
]


class TelegramBot:
    """Telegram bot for full remote JARVIS control (v13 API)."""

    def __init__(
        self,
        token: str,
        admin_id: str,
        command_handler: Callable[[str], Awaitable[str]] = None,
    ):
        self.token = token
        self.admin_id = str(admin_id)
        self.command_handler = command_handler
        self._updater: Optional[Updater] = None
        self._running = False
        self._loop = None
        self._jarvis = None  # Reference to JarvisAssistant
        self._dashboard = None  # Reference to dashboard

    def set_jarvis(self, jarvis):
        """Connect JARVIS instance for deep integration."""
        self._jarvis = jarvis

    def set_dashboard(self, dashboard):
        """Connect dashboard for camera/screenshot access."""
        self._dashboard = dashboard

    def _is_authorized(self, user_id: int) -> bool:
        return str(user_id) == self.admin_id

    def _auth_check(self, update: Update) -> bool:
        """Check authorization and respond if denied."""
        if not self._is_authorized(update.effective_user.id):
            update.message.reply_text("🔒 Access denied. Unauthorized user.")
            return False
        return True

    # ════════════════════════════════════════════════════
    # ── COMMANDS ──
    # ════════════════════════════════════════════════════

    def _start_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        update.message.reply_text(
            "🤖 JARVIS GOAT — Remote Control Active!\n\n"
            "📱 Commands:\n"
            "/status — System status\n"
            "/screenshot — Take screenshot\n"
            "/camera — Webcam capture\n"
            "/lock — Lock JARVIS\n"
            "/unlock PIN — Unlock\n"
            "/shell CMD — Run command\n"
            "/files PATH — List files\n"
            "/download PATH — Get file\n"
            "/volume N — Set volume\n"
            "/apps — Running apps\n"
            "/kill APP — Kill app\n"
            "/history — Recent chat\n"
            "/reflect — Self-reflection\n"
            "/dream — Dream mode\n\n"
            "💬 Or just type anything — JARVIS will process it!"
        )

    def _status_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        try:
            import psutil
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory()
            disk = psutil.disk_usage('C:\\')
            battery = psutil.sensors_battery()
            bat_str = f"{battery.percent}% {'⚡' if battery.power_plugged else '🔋'}" if battery else "N/A"

            status = (
                f"💻 JARVIS System Status\n"
                f"{'═' * 30}\n"
                f"🖥  CPU: {cpu}%\n"
                f"🧠 RAM: {ram.percent}% ({ram.used // (1024**3)}/{ram.total // (1024**3)} GB)\n"
                f"💾 Disk: {disk.percent}% ({disk.free // (1024**3)} GB free)\n"
                f"🔋 Battery: {bat_str}\n"
                f"⏰ Time: {datetime.now().strftime('%H:%M:%S')}\n"
            )

            # JARVIS-specific
            if self._jarvis:
                locked = "🔒 Locked" if getattr(self._jarvis, '_locked', False) else "🔓 Unlocked"
                status += f"🤖 JARVIS: {locked}\n"

                if hasattr(self._jarvis, 'singularity') and self._jarvis.singularity:
                    s = self._jarvis.singularity
                    status += (
                        f"📊 Commands (session): {s._commands_processed}\n"
                        f"📊 Commands (all-time): {s._all_stats.get('total_commands', 0)}\n"
                    )

            update.message.reply_text(status)
        except Exception as e:
            update.message.reply_text(f"Status error: {e}")

    def _screenshot_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        try:
            if not _PIL:
                update.message.reply_text("PIL not available for screenshots")
                return

            update.message.reply_text("📸 Taking screenshot...")
            img = ImageGrab.grab()

            buf = io.BytesIO()
            img.save(buf, format='PNG')
            buf.seek(0)

            update.message.reply_photo(
                photo=buf,
                caption=f"📸 Screenshot — {datetime.now().strftime('%H:%M:%S')}"
            )
        except Exception as e:
            update.message.reply_text(f"Screenshot error: {e}")

    def _camera_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        try:
            # Try dashboard frame first
            frame = None
            if self._dashboard and hasattr(self._dashboard, '_latest_frame'):
                frame = self._dashboard._latest_frame

            if frame is None and _CV2:
                update.message.reply_text("📷 Capturing webcam...")
                cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                if not cap.isOpened():
                    cap = cv2.VideoCapture(0)
                if cap.isOpened():
                    for _ in range(5):  # Skip first frames (auto-exposure)
                        cap.read()
                    ret, frame = cap.read()
                    cap.release()

            if frame is not None:
                _, buf = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                bio = io.BytesIO(buf.tobytes())
                update.message.reply_photo(
                    photo=bio,
                    caption=f"📷 Camera — {datetime.now().strftime('%H:%M:%S')}"
                )
            else:
                update.message.reply_text("Camera not available")
        except Exception as e:
            update.message.reply_text(f"Camera error: {e}")

    def _lock_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if self._jarvis and hasattr(self._jarvis, '_biometric'):
            bm = self._jarvis._biometric
            if bm and bm.is_setup_complete:
                bm.lock()
                if self._dashboard:
                    self._dashboard._queue_event("status", "locked")
                    self._dashboard.after(100, self._dashboard._show_lock_screen)
                update.message.reply_text("🔒 JARVIS locked!")
            else:
                update.message.reply_text("Security not set up yet")
        else:
            update.message.reply_text("Biometric not available")

    def _unlock_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        args = context.args
        if not args:
            update.message.reply_text("Usage: /unlock YOUR_PIN")
            return

        pin = " ".join(args).strip()
        if self._jarvis and hasattr(self._jarvis, '_biometric'):
            bm = self._jarvis._biometric
            if bm and bm.verify_pin(pin):
                bm.unlock()
                if self._dashboard:
                    self._dashboard.after(100, self._dashboard._hide_lock_screen)
                update.message.reply_text("🔓 JARVIS unlocked!")
            else:
                update.message.reply_text("❌ Wrong PIN")
        else:
            update.message.reply_text("Biometric not available")

    def _shell_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if not context.args:
            update.message.reply_text("Usage: /shell COMMAND")
            return

        cmd = " ".join(context.args)

        # Safety check
        cmd_lower = cmd.lower()
        for blocked in SHELL_BLACKLIST:
            if blocked in cmd_lower:
                update.message.reply_text(f"🛑 Blocked: '{blocked}' is not allowed remotely")
                return

        try:
            update.message.reply_text(f"⚡ Running: {cmd}")
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                timeout=30, cwd=str(Path.home() / "Desktop")
            )
            output = result.stdout or result.stderr or "(no output)"
            if len(output) > 3500:
                output = output[:3500] + "\n...(truncated)"
            update.message.reply_text(f"```\n{output}\n```", parse_mode="Markdown")
        except subprocess.TimeoutExpired:
            update.message.reply_text("⏰ Command timed out (30s limit)")
        except Exception as e:
            update.message.reply_text(f"Shell error: {e}")

    def _files_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        path = " ".join(context.args) if context.args else str(Path.home() / "Desktop")
        try:
            p = Path(path)
            if not p.exists():
                update.message.reply_text(f"Path not found: {path}")
                return

            items = sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
            lines = [f"📁 {path}\n{'═' * 30}"]
            for item in items[:50]:
                if item.is_dir():
                    lines.append(f"📂 {item.name}/")
                else:
                    size = item.stat().st_size
                    if size > 1024*1024:
                        s = f"{size / (1024*1024):.1f}MB"
                    elif size > 1024:
                        s = f"{size / 1024:.0f}KB"
                    else:
                        s = f"{size}B"
                    lines.append(f"📄 {item.name} ({s})")

            if len(items) > 50:
                lines.append(f"\n...and {len(items) - 50} more")

            update.message.reply_text("\n".join(lines))
        except Exception as e:
            update.message.reply_text(f"Files error: {e}")

    def _download_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if not context.args:
            update.message.reply_text("Usage: /download FILE_PATH")
            return

        path = " ".join(context.args)
        try:
            p = Path(path)
            if not p.exists() or not p.is_file():
                update.message.reply_text(f"File not found: {path}")
                return

            if p.stat().st_size > 50 * 1024 * 1024:  # 50MB limit
                update.message.reply_text("File too large (50MB max)")
                return

            update.message.reply_text(f"📤 Sending: {p.name}...")
            with open(p, 'rb') as f:
                update.message.reply_document(
                    document=f,
                    filename=p.name,
                    caption=f"📤 {p.name}"
                )
        except Exception as e:
            update.message.reply_text(f"Download error: {e}")

    def _volume_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if not context.args:
            update.message.reply_text("Usage: /volume 50 (0-100)")
            return

        try:
            vol = int(context.args[0])
            vol = max(0, min(100, vol))

            from tools.desktop_control import DesktopControl
            dc = DesktopControl()
            result = dc.set_volume(vol)
            update.message.reply_text(f"🔊 Volume set to {vol}%")
        except Exception as e:
            update.message.reply_text(f"Volume error: {e}")

    def _apps_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    info = proc.info
                    mem = info['memory_info'].rss / (1024*1024) if info.get('memory_info') else 0
                    if mem > 10:  # Only show processes using >10MB
                        processes.append((info['name'], info['pid'], mem))
                except Exception:
                    pass

            processes.sort(key=lambda x: x[2], reverse=True)
            lines = ["📱 Running Apps (>10MB):", "═" * 30]
            for name, pid, mem in processes[:25]:
                lines.append(f"  {name} (PID:{pid}) — {mem:.0f}MB")

            update.message.reply_text("\n".join(lines))
        except Exception as e:
            update.message.reply_text(f"Apps error: {e}")

    def _kill_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if not context.args:
            update.message.reply_text("Usage: /kill APP_NAME")
            return

        app_name = " ".join(context.args).lower()
        try:
            import psutil
            killed = 0
            for proc in psutil.process_iter(['name']):
                try:
                    if app_name in proc.info['name'].lower():
                        proc.kill()
                        killed += 1
                except Exception:
                    pass

            if killed > 0:
                update.message.reply_text(f"💀 Killed {killed} process(es) matching '{app_name}'")
            else:
                update.message.reply_text(f"No process found matching '{app_name}'")
        except Exception as e:
            update.message.reply_text(f"Kill error: {e}")

    def _history_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        try:
            if self._jarvis and hasattr(self._jarvis, 'memory'):
                msgs = self._jarvis.memory.get_recent_messages(10)
                lines = ["💬 Recent Conversations:", "═" * 30]
                for msg in msgs:
                    role = "🗣 You" if msg.get("role") == "user" else "🤖 JARVIS"
                    content = msg.get("content", "")[:100]
                    lines.append(f"{role}: {content}")

                update.message.reply_text("\n".join(lines))
            else:
                update.message.reply_text("Memory not available")
        except Exception as e:
            update.message.reply_text(f"History error: {e}")

    def _reflect_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if self._jarvis and hasattr(self._jarvis, 'singularity') and self._jarvis.singularity:
            result = self._jarvis.singularity.reflect()
            update.message.reply_text(result)
        else:
            update.message.reply_text("Singularity engine not available")

    def _dream_command(self, update: Update, context: CallbackContext):
        if not self._auth_check(update):
            return
        if self._jarvis and hasattr(self._jarvis, 'singularity') and self._jarvis.singularity:
            update.message.reply_text("💤 Entering dream mode...")
            if self._loop:
                future = asyncio.run_coroutine_threadsafe(
                    self._jarvis.singularity.enter_dream_mode(),
                    self._loop,
                )
                try:
                    result = future.result(timeout=30)
                    update.message.reply_text(result)
                except Exception as e:
                    update.message.reply_text(f"Dream error: {e}")
        else:
            update.message.reply_text("Singularity engine not available")

    # ════════════════════════════════════════════════════
    # ── MESSAGE HANDLER ──
    # ════════════════════════════════════════════════════

    def _handle_message(self, update: Update, context: CallbackContext):
        """Handle text messages — forward to JARVIS command pipeline."""
        if not self._auth_check(update):
            return

        user_text = update.message.text
        if not user_text:
            return

        logger.info(f"Telegram command from admin: {user_text}")

        if self.command_handler and self._loop:
            try:
                update.message.reply_text("🤔 Processing...")
                future = asyncio.run_coroutine_threadsafe(
                    self.command_handler(user_text),
                    self._loop,
                )
                result = future.result(timeout=120)
                if result:
                    # Split long messages
                    if len(result) > 4000:
                        for i in range(0, len(result), 4000):
                            update.message.reply_text(result[i:i+4000])
                    else:
                        update.message.reply_text(f"🤖 {result}")
                else:
                    update.message.reply_text("✅ Command processed, Boss!")
            except Exception as e:
                logger.error(f"Telegram command error: {e}")
                update.message.reply_text(f"❌ Error: {str(e)[:200]}")
        else:
            update.message.reply_text("JARVIS command handler not connected yet.")

    def _handle_photo(self, update: Update, context: CallbackContext):
        """Handle photo messages — analyze with JARVIS vision."""
        if not self._auth_check(update):
            return

        try:
            photo = update.message.photo[-1]  # Highest resolution
            file = context.bot.getFile(photo.file_id)

            # Save to temp
            temp_path = Path("temp/telegram_photo.jpg")
            temp_path.parent.mkdir(parents=True, exist_ok=True)
            file.download(str(temp_path))

            caption = update.message.caption or "Analyze this image"
            update.message.reply_text(f"🔍 Analyzing image: {caption}")

            if self.command_handler and self._loop:
                future = asyncio.run_coroutine_threadsafe(
                    self.command_handler(f"analyze image at {temp_path}: {caption}"),
                    self._loop,
                )
                result = future.result(timeout=60)
                update.message.reply_text(f"🤖 {result}" if result else "Analysis complete.")
        except Exception as e:
            update.message.reply_text(f"Photo analysis error: {e}")

    # ════════════════════════════════════════════════════
    # ── START / STOP ──
    # ════════════════════════════════════════════════════

    async def start(self):
        """Start the Telegram bot in a background thread."""
        if not _TELEGRAM_AVAILABLE:
            logger.error("python-telegram-bot not installed")
            return

        if not self.token:
            logger.warning("No Telegram token — bot disabled")
            return

        try:
            self._loop = asyncio.get_event_loop()

            self._updater = Updater(token=self.token, use_context=True)
            dp = self._updater.dispatcher

            # Register all command handlers
            dp.add_handler(CommandHandler("start", self._start_command))
            dp.add_handler(CommandHandler("status", self._status_command))
            dp.add_handler(CommandHandler("screenshot", self._screenshot_command))
            dp.add_handler(CommandHandler("camera", self._camera_command))
            dp.add_handler(CommandHandler("lock", self._lock_command))
            dp.add_handler(CommandHandler("unlock", self._unlock_command))
            dp.add_handler(CommandHandler("shell", self._shell_command))
            dp.add_handler(CommandHandler("files", self._files_command))
            dp.add_handler(CommandHandler("download", self._download_command))
            dp.add_handler(CommandHandler("volume", self._volume_command))
            dp.add_handler(CommandHandler("apps", self._apps_command))
            dp.add_handler(CommandHandler("kill", self._kill_command))
            dp.add_handler(CommandHandler("history", self._history_command))
            dp.add_handler(CommandHandler("reflect", self._reflect_command))
            dp.add_handler(CommandHandler("dream", self._dream_command))

            # Photo handler
            dp.add_handler(MessageHandler(Filters.photo, self._handle_photo))

            # Text message handler (must be last)
            dp.add_handler(
                MessageHandler(Filters.text & ~Filters.command, self._handle_message)
            )

            self._running = True
            logger.info(f"Telegram bot starting (admin: {self.admin_id})...")

            try:
                self._updater.start_polling(drop_pending_updates=True)
            except Exception as e:
                if "Conflict" in str(e):
                    logger.warning("Telegram bot conflict: Another instance is already running. Continuing without starting a new one.")
                else:
                    logger.error(f"Telegram polling failed: {e}")
                    raise e
            logger.info("📱 Telegram bot is running — remote control active!")

        except Exception as e:
            logger.warning(f"Telegram bot failed to start: {e}")
            self._running = False

    async def stop(self):
        if self._updater and self._running:
            try:
                self._updater.stop()
                logger.info("Telegram bot stopped")
            except Exception as e:
                logger.error(f"Telegram bot stop error: {e}")
            self._running = False

    async def send_message(self, text: str):
        if not self._updater or not self._running:
            return
        try:
            bot = self._updater.bot
            if len(text) > 4000:
                text = text[:4000] + "\n...(truncated)"
            bot.send_message(chat_id=int(self.admin_id), text=text)
        except Exception as e:
            logger.error(f"Telegram send error: {e}")

    async def send_photo(self, photo_path: str, caption: str = ""):
        if not self._updater or not self._running:
            return
        try:
            bot = self._updater.bot
            with open(photo_path, 'rb') as f:
                bot.send_photo(
                    chat_id=int(self.admin_id),
                    photo=f,
                    caption=caption or f"📷 {datetime.now().strftime('%H:%M:%S')}",
                )
        except Exception as e:
            logger.error(f"Telegram photo send error: {e}")

    async def send_document(self, document_path: str, caption: str = ""):
        if not self._updater or not self._running:
            return
        try:
            bot = self._updater.bot
            with open(document_path, 'rb') as f:
                bot.send_document(
                    chat_id=int(self.admin_id),
                    document=f,
                    caption=caption or os.path.basename(document_path),
                )
        except Exception as e:
            logger.error(f"Telegram document send error: {e}")

    @property
    def is_running(self) -> bool:
        return self._running
