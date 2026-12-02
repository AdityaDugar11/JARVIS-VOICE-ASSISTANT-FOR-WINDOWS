"""
JARVIS GOAT — Phase 10: The Singularity Engine
Self-awareness, performance journaling, dream mode, digital twin,
ethical reasoning, and proactive suggestions.
"""

import json
import os
import time
import asyncio
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict
from typing import Optional

from utils.logger import logger

# ════════════════════════════════════════════════════
# ── DATA PATHS ──
# ════════════════════════════════════════════════════
DATA_DIR = Path("data/singularity")
JOURNAL_DIR = DATA_DIR / "journal"
TWIN_DIR = DATA_DIR / "twin"
STATS_FILE = DATA_DIR / "stats.json"
PATTERNS_FILE = TWIN_DIR / "patterns.json"
ETHICAL_LOG = DATA_DIR / "ethical_log.json"

for d in [DATA_DIR, JOURNAL_DIR, TWIN_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ════════════════════════════════════════════════════
# ── ETHICAL BLACKLIST ──
# ════════════════════════════════════════════════════
DANGEROUS_COMMANDS = [
    "format c:", "format d:", "rm -rf /", "del /s /q c:\\",
    "rd /s /q c:\\windows", "rd /s /q c:\\users",
    "shutdown -s -t 0", "taskkill /f /im explorer",
    "net user", "reg delete", "bcdedit",
    "cipher /w:", "diskpart", "sfc /scannow",
    "send spam", "hack", "ddos", "brute force",
    "delete system32", "delete system files",
    "wipe disk", "destroy", "format drive",
    "ransomware", "keylogger", "exploit",
]

DANGEROUS_KEYWORDS = [
    "format entire", "delete everything", "wipe all",
    "hack into", "break into", "steal password",
    "send virus", "create malware", "phishing",
    "spy on", "stalk", "harass",
]


class SingularityEngine:
    """
    Phase 10: The Singularity — Self-aware, self-reflecting,
    proactive, ethical JARVIS.
    """

    def __init__(self, ollama=None, memory=None, config=None):
        self.ollama = ollama
        self.memory = memory
        self.config = config

        # ── Session Stats ──
        self._session_start = time.time()
        self._commands_processed = 0
        self._errors = 0
        self._actions_counter = Counter()  # action_type → count
        self._response_times = []  # list of (action, duration_ms)

        # ── Digital Twin ──
        self._patterns = self._load_json(PATTERNS_FILE, {
            "hourly_commands": {},     # hour → [commands]
            "app_usage": {},           # app → count
            "common_times": {},        # hour → activity
            "preferences": {},         # key → value
            "daily_command_counts": {},  # date → count
        })

        # ── Dream Mode ──
        self._dream_active = False
        self._last_interaction = time.time()
        self._dream_results = []

        # ── Stats ──
        self._all_stats = self._load_json(STATS_FILE, {
            "total_commands": 0,
            "total_errors": 0,
            "total_sessions": 0,
            "total_uptime_hours": 0,
            "first_run": datetime.now().isoformat(),
            "action_history": {},
        })
        self._all_stats["total_sessions"] += 1
        self._save_json(STATS_FILE, self._all_stats)

        logger.info("🧠 Singularity Engine initialized")

    # ════════════════════════════════════════════════════
    # ── JSON Helpers ──
    # ════════════════════════════════════════════════════
    def _load_json(self, path: Path, default=None):
        try:
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return default or {}

    def _save_json(self, path: Path, data):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Singularity save error: {e}")

    # ════════════════════════════════════════════════════
    # ── COMMAND TRACKING ──
    # ════════════════════════════════════════════════════
    def track_command(self, action: str, command: str = "", 
                      duration_ms: float = 0, error: bool = False):
        """Track every command for self-awareness."""
        self._commands_processed += 1
        self._actions_counter[action] += 1
        self._last_interaction = time.time()

        if error:
            self._errors += 1

        if duration_ms > 0:
            self._response_times.append((action, duration_ms))

        # Update all-time stats
        self._all_stats["total_commands"] += 1
        if error:
            self._all_stats["total_errors"] += 1
        hist = self._all_stats.get("action_history", {})
        hist[action] = hist.get(action, 0) + 1
        self._all_stats["action_history"] = hist

        # Digital Twin: track hourly patterns
        hour = str(datetime.now().hour)
        hourly = self._patterns.get("hourly_commands", {})
        if hour not in hourly:
            hourly[hour] = []
        hourly[hour].append(command[:50] if command else action)
        # Keep only last 100 per hour
        hourly[hour] = hourly[hour][-100:]
        self._patterns["hourly_commands"] = hourly

        # Track daily counts
        today = datetime.now().strftime("%Y-%m-%d")
        daily = self._patterns.get("daily_command_counts", {})
        daily[today] = daily.get(today, 0) + 1
        self._patterns["daily_command_counts"] = daily

        # Track app usage
        if action in ("open_app", "close_app", "focus_app"):
            app = command[:30] if command else "unknown"
            app_usage = self._patterns.get("app_usage", {})
            app_usage[app] = app_usage.get(app, 0) + 1
            self._patterns["app_usage"] = app_usage

        # Auto-save periodically
        if self._commands_processed % 10 == 0:
            self._save_json(STATS_FILE, self._all_stats)
            self._save_json(PATTERNS_FILE, self._patterns)

    # ════════════════════════════════════════════════════
    # ── SELF-AWARENESS: REFLECTION ──
    # ════════════════════════════════════════════════════
    def reflect(self) -> str:
        """
        JARVIS reflects on its performance.
        'Aaj ka reflection de' / 'How am I doing?'
        """
        uptime_sec = time.time() - self._session_start
        uptime_min = int(uptime_sec / 60)
        uptime_hr = uptime_min // 60
        uptime_min_rem = uptime_min % 60

        # Top actions
        top_actions = self._actions_counter.most_common(5)
        top_str = ", ".join(f"{a}({c})" for a, c in top_actions)

        # Avg response time
        avg_rt = 0
        if self._response_times:
            avg_rt = sum(t for _, t in self._response_times) / len(self._response_times)

        # Error rate
        error_rate = 0
        if self._commands_processed > 0:
            error_rate = (self._errors / self._commands_processed) * 100

        # All-time stats
        total_cmds = self._all_stats.get("total_commands", 0)
        total_sessions = self._all_stats.get("total_sessions", 0)

        lines = [
            "🧠 JARVIS Self-Reflection Report",
            "═" * 40,
            f"📊 Is Session:",
            f"  ⏱  Uptime: {uptime_hr}h {uptime_min_rem}m",
            f"  📝 Commands processed: {self._commands_processed}",
            f"  ❌ Errors: {self._errors} ({error_rate:.1f}%)",
            f"  ⚡ Avg response: {avg_rt:.0f}ms",
            f"  🔥 Top actions: {top_str or 'None yet'}",
            "",
            f"📈 All-Time Stats:",
            f"  📝 Total commands ever: {total_cmds}",
            f"  🔄 Total sessions: {total_sessions}",
            f"  📅 First activated: {self._all_stats.get('first_run', '?')[:10]}",
        ]

        # Performance assessment
        if error_rate < 5:
            lines.append("\n✅ Performance: Excellent — Bahut smooth chal raha hai, Boss!")
        elif error_rate < 15:
            lines.append("\n⚠️ Performance: Good — Kuch errors aaye, par overall theek hai.")
        else:
            lines.append("\n🔴 Performance: Needs improvement — Errors zyada ho rahe, fix karunga.")

        return "\n".join(lines)

    # ════════════════════════════════════════════════════
    # ── PERFORMANCE JOURNALING ──
    # ════════════════════════════════════════════════════
    def write_daily_journal(self) -> str:
        """Write a daily performance journal entry."""
        today = datetime.now().strftime("%Y-%m-%d")
        journal_file = JOURNAL_DIR / f"{today}.json"

        entry = {
            "date": today,
            "timestamp": datetime.now().isoformat(),
            "session_uptime_min": int((time.time() - self._session_start) / 60),
            "commands_processed": self._commands_processed,
            "errors": self._errors,
            "top_actions": dict(self._actions_counter.most_common(10)),
            "hourly_activity": dict(self._patterns.get("hourly_commands", {})),
        }

        # Append to existing or create new
        existing = []
        if journal_file.exists():
            try:
                existing = json.loads(journal_file.read_text(encoding="utf-8"))
                if not isinstance(existing, list):
                    existing = [existing]
            except Exception:
                existing = []

        existing.append(entry)
        self._save_json(journal_file, existing)

        return (
            f"📓 Journal entry saved for {today}:\n"
            f"  Commands: {self._commands_processed} | Errors: {self._errors}\n"
            f"  Top: {', '.join(list(entry['top_actions'].keys())[:5])}"
        )

    def get_journal(self, date: str = None) -> str:
        """Read a journal entry. Default = today."""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        journal_file = JOURNAL_DIR / f"{date}.json"

        if not journal_file.exists():
            return f"Koi journal entry nahi mili for {date}."

        try:
            data = json.loads(journal_file.read_text(encoding="utf-8"))
            if isinstance(data, list):
                data = data[-1]  # Latest entry

            lines = [
                f"📓 Journal — {date}",
                f"  ⏱  Uptime: {data.get('session_uptime_min', 0)} min",
                f"  📝 Commands: {data.get('commands_processed', 0)}",
                f"  ❌ Errors: {data.get('errors', 0)}",
                f"  🔥 Top: {', '.join(list(data.get('top_actions', {}).keys())[:5])}",
            ]
            return "\n".join(lines)
        except Exception as e:
            return f"Journal read error: {e}"

    # ════════════════════════════════════════════════════
    # ── DREAM MODE ──
    # ════════════════════════════════════════════════════
    async def enter_dream_mode(self) -> str:
        """
        Background processing during idle time.
        Cleanup, organize, optimize, prepare for tomorrow.
        """
        if self._dream_active:
            return "Already in dream mode, Boss!"

        self._dream_active = True
        self._dream_results = []
        logger.info("💤 Entering Dream Mode...")

        results = []

        # 1. Write journal
        try:
            journal = self.write_daily_journal()
            results.append(f"✅ {journal}")
        except Exception as e:
            results.append(f"❌ Journal: {e}")

        # 2. Cleanup temp files
        try:
            temp_dir = Path("temp")
            if temp_dir.exists():
                count = 0
                for f in temp_dir.iterdir():
                    if f.is_file() and f.suffix in ('.tmp', '.log', '.bak'):
                        age = time.time() - f.stat().st_mtime
                        if age > 86400:  # Older than 1 day
                            f.unlink()
                            count += 1
                results.append(f"✅ Cleaned {count} old temp files")
        except Exception as e:
            results.append(f"⚠️ Temp cleanup: {e}")

        # 3. Analyze usage patterns
        try:
            patterns = self._analyze_patterns()
            results.append(f"✅ Pattern analysis: {patterns}")
        except Exception as e:
            results.append(f"⚠️ Pattern analysis: {e}")

        # 4. Save all stats
        try:
            uptime_hr = (time.time() - self._session_start) / 3600
            self._all_stats["total_uptime_hours"] = round(
                self._all_stats.get("total_uptime_hours", 0) + uptime_hr, 2)
            self._save_json(STATS_FILE, self._all_stats)
            self._save_json(PATTERNS_FILE, self._patterns)
            results.append("✅ Stats saved")
        except Exception as e:
            results.append(f"⚠️ Stats save: {e}")

        # 5. Memory optimization (compact DB)
        try:
            if self.memory and hasattr(self.memory, 'optimize'):
                self.memory.optimize()
                results.append("✅ Memory DB optimized")
        except Exception:
            pass

        self._dream_results = results
        self._dream_active = False

        report = "\n".join(results)
        logger.info(f"💤 Dream Mode complete:\n{report}")
        return f"💤 Dream Mode Report:\n{report}"

    def get_dream_report(self) -> str:
        """Get the last dream mode results."""
        if not self._dream_results:
            return "Koi dream mode result nahi hai. JARVIS ne abhi dream mode use nahi kiya."
        return "💤 Last Dream Mode Report:\n" + "\n".join(self._dream_results)

    def should_enter_dream_mode(self) -> bool:
        """Check if it's time for dream mode (30+ min idle + nighttime)."""
        idle_time = time.time() - self._last_interaction
        current_hour = datetime.now().hour
        is_night = current_hour >= 23 or current_hour < 6
        is_idle = idle_time > 1800  # 30 minutes

        return is_night and is_idle

    # ════════════════════════════════════════════════════
    # ── DIGITAL TWIN ──
    # ════════════════════════════════════════════════════
    def _analyze_patterns(self) -> str:
        """Analyze user patterns for predictions."""
        hourly = self._patterns.get("hourly_commands", {})
        if not hourly:
            return "Not enough data yet"

        # Find peak hours
        hour_counts = {h: len(cmds) for h, cmds in hourly.items()}
        if hour_counts:
            peak_hour = max(hour_counts, key=hour_counts.get)
            self._patterns["preferences"]["peak_hour"] = peak_hour

        # Find most used apps
        apps = self._patterns.get("app_usage", {})
        if apps:
            top_app = max(apps, key=apps.get)
            self._patterns["preferences"]["favorite_app"] = top_app

        return f"Peak hour: {peak_hour}:00, Favorite: {apps.get(top_app, 'N/A') if apps else 'N/A'}"

    def predict_need(self) -> str:
        """Digital Twin: Predict what the owner might need right now."""
        current_hour = datetime.now().hour
        hour_str = str(current_hour)

        predictions = []

        # Time-based predictions
        hourly = self._patterns.get("hourly_commands", {})
        if hour_str in hourly:
            recent_cmds = hourly[hour_str][-10:]
            # Count command types
            cmd_types = Counter()
            for cmd in recent_cmds:
                cmd_lower = cmd.lower()
                if "chrome" in cmd_lower or "browser" in cmd_lower:
                    cmd_types["Browse internet"] += 1
                elif "code" in cmd_lower or "vs code" in cmd_lower:
                    cmd_types["Code"] += 1
                elif "music" in cmd_lower or "play" in cmd_lower:
                    cmd_types["Music/Media"] += 1
                elif "whatsapp" in cmd_lower or "message" in cmd_lower:
                    cmd_types["Communication"] += 1

            if cmd_types:
                top = cmd_types.most_common(1)[0]
                predictions.append(
                    f"🔮 Is time ({current_hour}:00) pe aap usually '{top[0]}' "
                    f"karte ho ({top[1]} times recorded)")

        # App suggestion
        apps = self._patterns.get("app_usage", {})
        if apps:
            top_apps = sorted(apps.items(), key=lambda x: x[1], reverse=True)[:3]
            app_list = ", ".join(f"{a}({c}x)" for a, c in top_apps)
            predictions.append(f"📱 Most used apps: {app_list}")

        # Daily command average
        daily = self._patterns.get("daily_command_counts", {})
        if daily:
            avg = sum(daily.values()) / max(len(daily), 1)
            today_str = datetime.now().strftime("%Y-%m-%d")
            today_count = daily.get(today_str, 0)
            predictions.append(
                f"📊 Today: {today_count} commands "
                f"(avg: {avg:.0f}/day)")

        if not predictions:
            return "🔮 Abhi enough data nahi hai prediction ke liye. Keep using JARVIS!"

        return "🔮 Digital Twin Predictions:\n" + "\n".join(predictions)

    # ════════════════════════════════════════════════════
    # ── ETHICAL REASONING ──
    # ════════════════════════════════════════════════════
    def ethical_check(self, command: str) -> dict:
        """
        Check if a command is ethically safe.
        Returns: {"safe": bool, "reason": str, "severity": str}
        """
        cmd_lower = command.lower().strip()

        # Check exact dangerous commands
        for danger in DANGEROUS_COMMANDS:
            if danger in cmd_lower:
                result = {
                    "safe": False,
                    "reason": (
                        f"🛑 Boss, '{danger}' ek dangerous command hai. "
                        f"Ye system ko permanently damage kar sakta hai. "
                        f"Main ye execute nahi karunga — aapki safety pehle."
                    ),
                    "severity": "critical",
                }
                self._log_ethical_event(command, result)
                return result

        # Check keywords
        for keyword in DANGEROUS_KEYWORDS:
            if keyword in cmd_lower:
                result = {
                    "safe": False,
                    "reason": (
                        f"⚠️ Boss, ye command mein '{keyword}' hai jo harmful ho sakta hai. "
                        f"Main ethically ye allow karne mein comfortable nahi hoon. "
                        f"Agar aapko genuinely zaroori hai toh mujhe detail mein batao."
                    ),
                    "severity": "high",
                }
                self._log_ethical_event(command, result)
                return result

        return {"safe": True, "reason": "", "severity": "none"}

    def _log_ethical_event(self, command: str, result: dict):
        """Log ethical decisions for accountability."""
        try:
            log = self._load_json(ETHICAL_LOG, [])
            if not isinstance(log, list):
                log = []
            log.append({
                "timestamp": datetime.now().isoformat(),
                "command": command[:100],
                "safe": result["safe"],
                "severity": result["severity"],
                "reason": result["reason"][:200],
            })
            # Keep last 100
            self._save_json(ETHICAL_LOG, log[-100:])
        except Exception:
            pass

    # ════════════════════════════════════════════════════
    # ── STATUS ──
    # ════════════════════════════════════════════════════
    def get_status(self) -> str:
        """Get full singularity engine status."""
        uptime = int((time.time() - self._session_start) / 60)
        idle = int((time.time() - self._last_interaction) / 60)

        lines = [
            "🧠 Singularity Engine Status",
            "═" * 35,
            f"  ⏱  Session uptime: {uptime} min",
            f"  📝 Commands this session: {self._commands_processed}",
            f"  ❌ Errors: {self._errors}",
            f"  💤 Dream mode: {'ACTIVE' if self._dream_active else 'Standby'}",
            f"  ⏸  Idle time: {idle} min",
            f"  📊 Total commands (all-time): {self._all_stats.get('total_commands', 0)}",
            f"  🔄 Total sessions: {self._all_stats.get('total_sessions', 0)}",
            f"  ⏱  Total uptime: {self._all_stats.get('total_uptime_hours', 0):.1f} hours",
        ]

        # Top 3 all-time actions
        hist = self._all_stats.get("action_history", {})
        if hist:
            top = sorted(hist.items(), key=lambda x: x[1], reverse=True)[:3]
            top_str = ", ".join(f"{a}({c})" for a, c in top)
            lines.append(f"  🔥 Top actions (all-time): {top_str}")

        return "\n".join(lines)

    # ════════════════════════════════════════════════════
    # ── SHUTDOWN ──
    # ════════════════════════════════════════════════════
    def shutdown(self):
        """Save all data on shutdown."""
        try:
            uptime_hr = (time.time() - self._session_start) / 3600
            self._all_stats["total_uptime_hours"] = round(
                self._all_stats.get("total_uptime_hours", 0) + uptime_hr, 2)
            self._save_json(STATS_FILE, self._all_stats)
            self._save_json(PATTERNS_FILE, self._patterns)
            self.write_daily_journal()
            logger.info("🧠 Singularity Engine shutdown complete — data saved")
        except Exception as e:
            logger.error(f"Singularity shutdown error: {e}")
