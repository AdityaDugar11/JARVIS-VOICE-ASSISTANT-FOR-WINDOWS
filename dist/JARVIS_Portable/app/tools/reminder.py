"""
JARVIS GOAT — Reminder & Timer System
Set voice reminders and timers that JARVIS speaks when done.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional, Callable, Awaitable

from utils.logger import logger
from utils.error_handler import handle_errors


class ReminderManager:
    """Manage timers and reminders with voice callbacks."""

    def __init__(self):
        self._reminders = []   # List of active reminders
        self._tasks = []       # asyncio tasks for tracking

    @handle_errors(user_message="Reminder set karne mein problem, Boss.")
    async def set_timer(
        self,
        seconds: int,
        message: str = "Timer done!",
        speak_callback: Callable[[str], Awaitable] = None,
    ) -> str:
        """Set a timer for N seconds. Speaks the message when done."""
        seconds = max(1, int(seconds))
        logger.info(f"Timer set: {seconds}s — '{message}'")

        async def _timer_task():
            await asyncio.sleep(seconds)
            announcement = f"Boss, timer complete! {message}"
            logger.info(f"Timer fired: {announcement}")
            if speak_callback:
                await speak_callback(announcement)

        task = asyncio.create_task(_timer_task())
        self._tasks.append(task)
        self._reminders.append({
            "type": "timer",
            "seconds": seconds,
            "message": message,
            "set_at": datetime.now().isoformat(),
        })

        if seconds >= 60:
            mins = seconds // 60
            secs = seconds % 60
            time_str = f"{mins} minute" + (f" {secs} second" if secs else "")
        else:
            time_str = f"{seconds} second"
        return f"{time_str} ka timer laga diya, Boss!"

    @handle_errors(user_message="Reminder set karne mein problem, Boss.")
    async def set_reminder(
        self,
        minutes: int,
        message: str,
        speak_callback: Callable[[str], Awaitable] = None,
    ) -> str:
        """Set a reminder for N minutes from now."""
        minutes = max(1, int(minutes))
        seconds = minutes * 60
        logger.info(f"Reminder set: {minutes} min — '{message}'")

        async def _reminder_task():
            await asyncio.sleep(seconds)
            announcement = f"Boss, yaad dilana tha: {message}"
            logger.info(f"Reminder fired: {announcement}")
            if speak_callback:
                await speak_callback(announcement)

        task = asyncio.create_task(_reminder_task())
        self._tasks.append(task)
        self._reminders.append({
            "type": "reminder",
            "minutes": minutes,
            "message": message,
            "set_at": datetime.now().isoformat(),
            "fires_at": (datetime.now() + timedelta(minutes=minutes)).strftime("%H:%M"),
        })

        return f"{minutes} minute baad yaad dilaunga: {message}"

    def list_reminders(self) -> str:
        """List all active reminders."""
        if not self._reminders:
            return "Koi reminder set nahi hai, Boss."

        lines = ["Active reminders:"]
        for i, r in enumerate(self._reminders, 1):
            if r["type"] == "timer":
                lines.append(f"  {i}. Timer: {r['seconds']}s — {r['message']}")
            else:
                lines.append(f"  {i}. Reminder at {r.get('fires_at', '?')}: {r['message']}")
        return "\n".join(lines)

    async def cancel_all(self) -> str:
        """Cancel all reminders."""
        for task in self._tasks:
            task.cancel()
        self._tasks.clear()
        self._reminders.clear()
        return "Sab reminders cancel kar diye, Boss!"
