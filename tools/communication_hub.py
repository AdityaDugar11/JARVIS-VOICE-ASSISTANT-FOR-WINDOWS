"""
JARVIS GOAT — Communication Hub
Unified inbox (Telegram + Email), meeting scheduler,
and smart home control framework.
"""

import asyncio
import imaplib
import email
import json
import os
import re
import subprocess
from datetime import datetime, timedelta
from email.header import decode_header
from typing import Optional, List, Dict

from utils.logger import logger

# ── Paths ────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMM_DIR = os.path.join(PROJECT_ROOT, "data", "communication")
MEETINGS_DB = os.path.join(COMM_DIR, "meetings.json")
SMART_HOME_DB = os.path.join(COMM_DIR, "smart_home.json")
INBOX_CACHE = os.path.join(COMM_DIR, "inbox_cache.json")

os.makedirs(COMM_DIR, exist_ok=True)


class UnifiedInbox:
    """
    Unified inbox — aggregates messages from Telegram + Email.
    Shows all messages in one view.
    """

    def __init__(self):
        self._email_host = os.getenv("IMAP_HOST", "imap.gmail.com")
        # Load credentials from environment variables (.env)
        self._email_user = os.getenv("EMAIL_ADDRESS", "")
        self._email_pass = os.getenv("EMAIL_APP_PASSWORD", "")
        self._inbox_cache: List[dict] = self._load_cache()

    def _load_cache(self) -> list:
        try:
            if os.path.exists(INBOX_CACHE):
                with open(INBOX_CACHE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_cache(self):
        try:
            with open(INBOX_CACHE, 'w', encoding='utf-8') as f:
                json.dump(self._inbox_cache[-100:], f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    async def fetch_emails(self, count: int = 10) -> List[dict]:
        """Fetch recent emails from IMAP server."""
        if not self._email_user or not self._email_pass:
            return []

        emails_list = []
        try:
            mail = imaplib.IMAP4_SSL(self._email_host)
            mail.login(self._email_user, self._email_pass)
            mail.select("inbox")

            _, data = mail.search(None, "ALL")
            mail_ids = data[0].split()

            # Get last N emails
            for mail_id in mail_ids[-count:]:
                _, msg_data = mail.fetch(mail_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])

                        subject = ""
                        subject_header = decode_header(msg["Subject"])
                        for part, enc in subject_header:
                            if isinstance(part, bytes):
                                subject += part.decode(enc or 'utf-8', errors='ignore')
                            else:
                                subject += str(part)

                        sender = msg.get("From", "Unknown")
                        date_str = msg.get("Date", "")

                        # Get body preview
                        body = ""
                        if msg.is_multipart():
                            for part in msg.walk():
                                if part.get_content_type() == "text/plain":
                                    body = part.get_payload(decode=True).decode(
                                        errors='ignore')[:200]
                                    break
                        else:
                            body = msg.get_payload(decode=True).decode(
                                errors='ignore')[:200]

                        emails_list.append({
                            "source": "email",
                            "from": sender,
                            "subject": subject,
                            "preview": body.strip()[:150],
                            "date": date_str,
                            "read": False,
                        })

            mail.logout()
        except Exception as e:
            logger.warning(f"Email fetch error: {e}")

        return emails_list

    async def get_unified_inbox(self, email_count: int = 10,
                                 telegram_messages: list = None) -> str:
        """
        Get unified inbox combining Email + Telegram messages.
        """
        lines = ["📬 Unified Inbox:"]

        # Fetch emails
        emails = await self.fetch_emails(email_count)
        if emails:
            lines.append(f"\n📧 Email ({len(emails)} messages):")
            for i, em in enumerate(emails[-5:], 1):
                sender = em["from"].split("<")[0].strip()[:25]
                subject = em["subject"][:40]
                lines.append(f"  {i}. [{sender}] {subject}")
        else:
            lines.append("\n📧 Email: Not configured or no messages")

        # Telegram messages (if available)
        if telegram_messages:
            lines.append(f"\n📱 Telegram ({len(telegram_messages)} messages):")
            for i, msg in enumerate(telegram_messages[-5:], 1):
                lines.append(f"  {i}. {msg.get('text', '')[:50]}")
        else:
            lines.append("\n📱 Telegram: No recent messages")

        lines.append(f"\n🕐 Last checked: {datetime.now().strftime('%I:%M %p')}")
        return "\n".join(lines)


class MeetingScheduler:
    """
    Basic meeting scheduler using Windows Task Scheduler
    and JSON-based meeting storage.
    """

    def __init__(self):
        self._meetings: List[dict] = self._load_meetings()

    def _load_meetings(self) -> list:
        try:
            if os.path.exists(MEETINGS_DB):
                with open(MEETINGS_DB, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_meetings(self):
        try:
            with open(MEETINGS_DB, 'w', encoding='utf-8') as f:
                json.dump(self._meetings, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def schedule_meeting(self, title: str, date_str: str,
                         time_str: str, duration: int = 60,
                         attendees: str = "",
                         notes: str = "") -> str:
        """
        Schedule a new meeting.
        
        Args:
            title: Meeting title
            date_str: Date (dd/mm/yyyy or today/tomorrow)
            time_str: Time (HH:MM in 24hr or "3pm")
            duration: Duration in minutes
            attendees: Comma-separated attendee names
            notes: Meeting notes
        """
        # Parse date
        now = datetime.now()
        if date_str.lower() == "today":
            meeting_date = now.strftime("%Y-%m-%d")
        elif date_str.lower() == "tomorrow":
            meeting_date = (now + timedelta(days=1)).strftime("%Y-%m-%d")
        else:
            for fmt in ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m"]:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    if fmt in ("%d/%m",):
                        dt = dt.replace(year=now.year)
                    meeting_date = dt.strftime("%Y-%m-%d")
                    break
                except ValueError:
                    continue
            else:
                return f"Date format samajh nahi aaya: '{date_str}'. Use dd/mm/yyyy"

        # Parse time
        time_str = time_str.strip().lower()
        try:
            if "pm" in time_str or "am" in time_str:
                t = datetime.strptime(time_str.replace(" ", ""), "%I%p" if ":" not in time_str else "%I:%M%p")
            else:
                t = datetime.strptime(time_str, "%H:%M")
            meeting_time = t.strftime("%H:%M")
        except ValueError:
            return f"Time format samajh nahi aaya: '{time_str}'. Use HH:MM or '3pm'"

        meeting = {
            "id": len(self._meetings) + 1,
            "title": title,
            "date": meeting_date,
            "time": meeting_time,
            "duration": duration,
            "attendees": [a.strip() for a in attendees.split(",") if a.strip()],
            "notes": notes,
            "status": "scheduled",
            "created": now.isoformat(),
        }

        self._meetings.append(meeting)
        self._save_meetings()

        # Calculate countdown
        meeting_dt = datetime.strptime(f"{meeting_date} {meeting_time}", "%Y-%m-%d %H:%M")
        delta = meeting_dt - now
        if delta.total_seconds() > 0:
            hours = int(delta.total_seconds() // 3600)
            mins = int((delta.total_seconds() % 3600) // 60)
            countdown = f" ({hours}h {mins}m se hai)"
        else:
            countdown = " (already passed)"

        attendee_str = f"\n  👥 Attendees: {', '.join(meeting['attendees'])}" if meeting['attendees'] else ""

        return (
            f"✅ Meeting scheduled!\n"
            f"  📋 {title}\n"
            f"  📅 {meeting_date} at {meeting_time}{countdown}\n"
            f"  ⏱️ Duration: {duration} min"
            f"{attendee_str}"
        )

    async def list_meetings(self, upcoming_only: bool = True) -> str:
        """List all scheduled meetings."""
        if not self._meetings:
            return "📅 Koi meeting scheduled nahi hai, Boss."

        now = datetime.now()
        meetings = self._meetings

        if upcoming_only:
            meetings = [
                m for m in meetings
                if datetime.strptime(f"{m['date']} {m['time']}",
                                     "%Y-%m-%d %H:%M") >= now
            ]

        if not meetings:
            return "📅 Koi upcoming meeting nahi hai."

        lines = [f"📅 {'Upcoming' if upcoming_only else 'All'} Meetings ({len(meetings)}):"]
        for m in sorted(meetings, key=lambda x: f"{x['date']} {x['time']}"):
            meeting_dt = datetime.strptime(f"{m['date']} {m['time']}", "%Y-%m-%d %H:%M")
            delta = meeting_dt - now
            if delta.total_seconds() > 0:
                if delta.days > 0:
                    countdown = f"in {delta.days}d"
                else:
                    hours = int(delta.total_seconds() // 3600)
                    countdown = f"in {hours}h"
            else:
                countdown = "passed"

            status_icon = "🟢" if m.get("status") == "scheduled" else "⚪"
            lines.append(
                f"  {status_icon} [{m['id']}] {m['title']}\n"
                f"      {m['date']} at {m['time']} | {m['duration']}min | {countdown}"
            )

        return "\n".join(lines)

    def cancel_meeting(self, meeting_id: int) -> str:
        """Cancel a meeting by ID."""
        for m in self._meetings:
            if m.get("id") == meeting_id:
                m["status"] = "cancelled"
                self._save_meetings()
                return f"✅ Meeting '{m['title']}' cancelled."
        return f"Meeting #{meeting_id} nahi mila."

    async def get_next_meeting(self) -> Optional[str]:
        """Get the next upcoming meeting."""
        now = datetime.now()
        upcoming = []
        for m in self._meetings:
            if m.get("status") != "scheduled":
                continue
            try:
                meeting_dt = datetime.strptime(
                    f"{m['date']} {m['time']}", "%Y-%m-%d %H:%M"
                )
                if meeting_dt > now:
                    upcoming.append((meeting_dt, m))
            except ValueError:
                continue

        if not upcoming:
            return None

        upcoming.sort()
        next_dt, next_m = upcoming[0]
        delta = next_dt - now
        if delta.days > 0:
            countdown = f"{delta.days} din mein"
        else:
            hours = int(delta.total_seconds() // 3600)
            mins = int((delta.total_seconds() % 3600) // 60)
            countdown = f"{hours}h {mins}m mein"

        return (
            f"📅 Next meeting: {next_m['title']}\n"
            f"   {next_m['date']} at {next_m['time']} ({countdown})"
        )

    def get_meeting_reminder_context(self) -> str:
        """Get meeting context for LLM injection (upcoming in 30 min)."""
        now = datetime.now()
        for m in self._meetings:
            if m.get("status") != "scheduled":
                continue
            try:
                meeting_dt = datetime.strptime(
                    f"{m['date']} {m['time']}", "%Y-%m-%d %H:%M"
                )
                delta = (meeting_dt - now).total_seconds()
                if 0 < delta <= 1800:  # Within 30 minutes
                    mins = int(delta / 60)
                    return (
                        f"\n[MEETING ALERT] '{m['title']}' meeting {mins} min mein hai! "
                        f"Remind the user."
                    )
            except ValueError:
                continue
        return ""


class SmartHomeControl:
    """
    Smart home control framework.
    Sends HTTP commands to IoT devices (like smart plugs, lights, etc.)
    Extensible — supports any device with an HTTP API.
    """

    def __init__(self):
        self._devices: Dict[str, dict] = self._load_devices()

    def _load_devices(self) -> dict:
        try:
            if os.path.exists(SMART_HOME_DB):
                with open(SMART_HOME_DB, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_devices(self):
        try:
            with open(SMART_HOME_DB, 'w', encoding='utf-8') as f:
                json.dump(self._devices, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def add_device(self, name: str, device_type: str,
                   ip: str, port: int = 80,
                   api_on: str = "/on",
                   api_off: str = "/off") -> str:
        """
        Register a smart home device.
        
        Args:
            name: Device name (e.g., "bedroom_light")
            device_type: Type (light, fan, ac, plug, tv)
            ip: Device IP on LAN
            port: Device port
            api_on: API endpoint to turn ON
            api_off: API endpoint to turn OFF
        """
        self._devices[name.lower()] = {
            "name": name,
            "type": device_type,
            "ip": ip,
            "port": port,
            "api_on": api_on,
            "api_off": api_off,
            "status": "unknown",
        }
        self._save_devices()
        return f"✅ Device '{name}' ({device_type}) registered at {ip}:{port}"

    async def control_device(self, name: str, action: str) -> str:
        """
        Control a smart home device.
        
        Args:
            name: Device name
            action: "on", "off", "toggle"
        """
        name_lower = name.lower()
        device = self._devices.get(name_lower)

        if not device:
            # Try fuzzy match
            for key, dev in self._devices.items():
                if name_lower in key or key in name_lower:
                    device = dev
                    break

        if not device:
            available = ", ".join(self._devices.keys()) if self._devices else "none"
            return f"Device '{name}' nahi mila. Available: {available}"

        endpoint = device["api_on"] if action.lower() in ("on", "turn on", "chalu") \
            else device["api_off"]

        url = f"http://{device['ip']}:{device['port']}{endpoint}"

        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        device["status"] = action
                        self._save_devices()
                        return f"✅ {device['name']} ({device['type']}) → {action.upper()}"
                    else:
                        return f"Device ne {resp.status} return kiya."
        except ImportError:
            # Fallback to requests or urllib
            try:
                import urllib.request
                req = urllib.request.urlopen(url, timeout=5)
                if req.status == 200:
                    device["status"] = action
                    self._save_devices()
                    return f"✅ {device['name']} ({device['type']}) → {action.upper()}"
            except Exception as e:
                return f"Device control error: {e}"
        except Exception as e:
            return f"Device '{name}' se connect nahi ho paya: {e}"

    async def list_devices(self) -> str:
        """List all registered smart home devices."""
        if not self._devices:
            return (
                "🏠 Koi smart device registered nahi hai.\n"
                "Add karo: 'add smart device bedroom_light light 192.168.1.50'"
            )

        lines = ["🏠 Smart Home Devices:"]
        for name, dev in self._devices.items():
            status_icon = "🟢" if dev.get("status") == "on" else "🔴" if dev.get("status") == "off" else "⚪"
            lines.append(
                f"  {status_icon} {dev['name']} ({dev['type']}) — {dev['ip']}:{dev['port']}"
            )
        return "\n".join(lines)

    def remove_device(self, name: str) -> str:
        """Remove a registered device."""
        name_lower = name.lower()
        if name_lower in self._devices:
            del self._devices[name_lower]
            self._save_devices()
            return f"✅ Device '{name}' removed."
        return f"Device '{name}' nahi mila."
