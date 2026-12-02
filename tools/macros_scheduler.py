"""
JARVIS GOAT — Phase 6: Voice Macros & Scheduled Tasks
Custom voice shortcuts and cron-like task scheduling.
"""

import asyncio
import json
import os
import time
import threading
from datetime import datetime, timedelta
from typing import Callable, Awaitable, Optional

from utils.logger import logger
from utils.error_handler import handle_errors


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MACROS_FILE = os.path.join(DATA_DIR, "macros.json")
SCHEDULES_FILE = os.path.join(DATA_DIR, "schedules.json")


class VoiceMacros:
    """Custom voice macros — 'When I say X, do Y'."""

    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._macros = self._load()

    def _load(self) -> dict:
        try:
            if os.path.exists(MACROS_FILE):
                with open(MACROS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save(self):
        with open(MACROS_FILE, "w", encoding="utf-8") as f:
            json.dump(self._macros, f, indent=2, ensure_ascii=False)

    @handle_errors(user_message="Macro save karne mein problem, Boss.")
    async def create_macro(self, trigger: str, action: str, params: dict) -> str:
        """
        Create a voice macro.
        
        Args:
            trigger: The phrase that triggers the macro (e.g., "good morning")
            action: The action to execute (e.g., "open_app")
            params: Action parameters
        """
        trigger_lower = trigger.lower().strip()
        self._macros[trigger_lower] = {
            "trigger": trigger,
            "action": action,
            "params": params,
            "created": datetime.now().isoformat(),
        }
        self._save()
        logger.info(f"Macro created: '{trigger}' → {action}")
        return f"Macro set ho gaya, Boss! Jab '{trigger}' bologe, main '{action}' karunga."

    @handle_errors(user_message="Macro delete karne mein problem, Boss.")
    async def delete_macro(self, trigger: str) -> str:
        """Delete a macro."""
        trigger_lower = trigger.lower().strip()
        if trigger_lower in self._macros:
            del self._macros[trigger_lower]
            self._save()
            return f"Macro '{trigger}' delete kar diya, Boss."
        return f"'{trigger}' wala macro nahi mila, Boss."

    async def list_macros(self) -> str:
        """List all macros."""
        if not self._macros:
            return "Koi macro set nahi hai, Boss."

        lines = []
        for key, data in self._macros.items():
            lines.append(f"• \"{data['trigger']}\" → {data['action']} ({data.get('params', {})})")

        return f"Voice Macros ({len(self._macros)}):\n" + "\n".join(lines)

    def check_macro(self, text: str) -> Optional[dict]:
        """Check if text matches any macro trigger. Returns macro data or None."""
        text_lower = text.lower().strip()
        for trigger, data in self._macros.items():
            if trigger in text_lower:
                return data
        return None


class TaskScheduler:
    """Schedule recurring or one-time tasks."""

    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._tasks = self._load()
        self._running = False
        self._command_handler = None

    def _load(self) -> list:
        try:
            if os.path.exists(SCHEDULES_FILE):
                with open(SCHEDULES_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save(self):
        with open(SCHEDULES_FILE, "w", encoding="utf-8") as f:
            json.dump(self._tasks, f, indent=2, ensure_ascii=False)

    def set_command_handler(self, handler: Callable):
        """Set the function that executes JARVIS commands."""
        self._command_handler = handler

    @handle_errors(user_message="Task schedule karne mein problem, Boss.")
    async def schedule_task(
        self,
        command: str,
        time_str: str = None,
        repeat: str = None,
        delay_minutes: int = None,
    ) -> str:
        """
        Schedule a task.
        
        Args:
            command: The command to execute (e.g., "open chrome")
            time_str: Time to run (e.g., "09:00", "14:30") 
            repeat: "daily", "hourly", "once"
            delay_minutes: Run after X minutes from now
        """
        task = {
            "command": command,
            "repeat": repeat or "once",
            "created": datetime.now().isoformat(),
            "active": True,
        }

        if delay_minutes:
            run_at = datetime.now() + timedelta(minutes=delay_minutes)
            task["next_run"] = run_at.isoformat()
            task["type"] = "delay"
        elif time_str:
            today = datetime.now()
            hour, minute = map(int, time_str.split(":"))
            run_at = today.replace(hour=hour, minute=minute, second=0)
            if run_at <= datetime.now():
                run_at += timedelta(days=1)
            task["next_run"] = run_at.isoformat()
            task["time"] = time_str
            task["type"] = "scheduled"
        else:
            return "Time ya delay batao, Boss."

        self._tasks.append(task)
        self._save()

        logger.info(f"Task scheduled: '{command}' at {task['next_run']}")
        return f"Task schedule ho gaya, Boss! '{command}' {task['next_run'][:16]} pe chalega."

    @handle_errors(user_message="Task delete karne mein problem, Boss.")
    async def cancel_task(self, index: int) -> str:
        """Cancel a scheduled task by index."""
        if 0 <= index < len(self._tasks):
            removed = self._tasks.pop(index)
            self._save()
            return f"Task '{removed['command']}' cancel kar diya, Boss."
        return "Task nahi mila, Boss."

    async def list_tasks(self) -> str:
        """List all scheduled tasks."""
        active = [t for t in self._tasks if t.get("active", True)]
        if not active:
            return "Koi scheduled task nahi hai, Boss."

        lines = []
        for i, task in enumerate(active):
            next_run = task.get("next_run", "?")[:16]
            lines.append(f"{i + 1}. \"{task['command']}\" — {next_run} ({task.get('repeat', 'once')})")

        return f"Scheduled Tasks ({len(active)}):\n" + "\n".join(lines)

    async def start_scheduler(self, speak_callback=None):
        """Start the background scheduler loop."""
        self._running = True
        logger.info("Task scheduler started")

        while self._running:
            now = datetime.now()

            for task in self._tasks[:]:
                if not task.get("active", True):
                    continue

                try:
                    next_run = datetime.fromisoformat(task["next_run"])
                    if now >= next_run:
                        # Execute the task
                        logger.info(f"Executing scheduled task: {task['command']}")

                        if speak_callback:
                            await speak_callback(f"Scheduled task chal raha hai: {task['command']}")

                        if self._command_handler:
                            await self._command_handler(task["command"])

                        # Handle repeat
                        if task.get("repeat") == "daily":
                            task["next_run"] = (next_run + timedelta(days=1)).isoformat()
                        elif task.get("repeat") == "hourly":
                            task["next_run"] = (next_run + timedelta(hours=1)).isoformat()
                        else:
                            task["active"] = False

                        self._save()

                except Exception as e:
                    logger.error(f"Scheduler error: {e}")

            await asyncio.sleep(30)  # Check every 30 seconds

    def stop_scheduler(self):
        """Stop the scheduler."""
        self._running = False
