"""
JARVIS GOAT — Phase 15: JARVIS FINAL — THE COMPLETE FORM
Vision Mastery, System Intelligence, Social Intelligence, Natural Conversation.

Features:
  - QR/Barcode scanning → auto-open URL or copy data
  - Document/receipt/business card scanning via OCR
  - System cleanup, startup optimization, speed test
  - Battery optimization, error log analysis
  - Smart reply generation, email drafting
  - Story/joke generation
  - Enhanced conversation with personality evolution
"""

import os
import sys
import json
import subprocess
import time
import re
import socket
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from utils.logger import logger

DATA_DIR = os.path.join("data", "phase15")
os.makedirs(DATA_DIR, exist_ok=True)


# ══════════════════════════════════════════════════════════════
# ── VISION MASTERY ──
# ══════════════════════════════════════════════════════════════

class VisionMaster:
    """QR scanning, document scanning, receipt parsing, business card extraction."""

    def __init__(self):
        self._qr_decoder = None
        try:
            import cv2
            self._qr_decoder = cv2.QRCodeDetector()
        except Exception:
            pass
        logger.info("👁️ Vision Master initialized")

    def scan_qr(self, frame) -> str:
        """Scan QR code from camera frame."""
        if self._qr_decoder is None:
            return "OpenCV QR decoder not available."
        try:
            import cv2
            data, bbox, _ = self._qr_decoder.detectAndDecode(frame)
            if data:
                # Auto-detect type
                if data.startswith("http"):
                    os.startfile(data)
                    return f"🔗 QR Code → URL opened: {data}"
                elif "@" in data:
                    return f"📧 QR Code → Email: {data}"
                elif data.isdigit() and len(data) > 8:
                    return f"📱 QR Code → Phone: {data}"
                else:
                    return f"📋 QR Code Data: {data}"
            return "No QR code detected in frame."
        except Exception as e:
            return f"QR scan error: {e}"

    def scan_barcode(self, frame) -> str:
        """Scan barcode from camera frame."""
        try:
            import cv2
            # Use OpenCV barcode detector
            detector = cv2.barcode.BarcodeDetector()
            retval, decoded_info, decoded_type, points = detector.detectAndDecode(frame)
            if retval and decoded_info:
                results = []
                for info, btype in zip(decoded_info, decoded_type):
                    if info:
                        results.append(f"  📊 {btype}: {info}")
                if results:
                    return "Barcodes found:\n" + "\n".join(results)
            return "No barcode detected."
        except Exception as e:
            return f"Barcode scan error: {e}"

    def scan_document(self, frame) -> str:
        """Extract text from document in camera frame using OCR."""
        try:
            import cv2
            from PIL import Image
            import pytesseract

            # Convert to grayscale and threshold for better OCR
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

            pil_img = Image.fromarray(thresh)
            text = pytesseract.image_to_string(pil_img, lang="eng+hin")
            text = text.strip()

            if text:
                return f"📄 Document Text:\n{text[:2000]}"
            return "Document mein text nahi mila."
        except ImportError:
            return "pytesseract install nahi hai. Run: pip install pytesseract"
        except Exception as e:
            return f"Document scan error: {e}"

    def scan_receipt(self, frame) -> str:
        """Extract items and amounts from receipt."""
        try:
            import cv2
            from PIL import Image
            import pytesseract

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 140, 255, cv2.THRESH_BINARY)

            pil_img = Image.fromarray(thresh)
            text = pytesseract.image_to_string(pil_img)

            # Parse amounts
            amounts = re.findall(r'[\₹\$]?\s*(\d+\.?\d*)', text)
            lines = [l.strip() for l in text.split("\n") if l.strip()]

            result = "🧾 Receipt Scan:\n"
            for line in lines[:20]:
                result += f"  {line}\n"

            if amounts:
                total_candidates = [float(a) for a in amounts if float(a) > 10]
                if total_candidates:
                    result += f"\n💰 Possible total: ₹{max(total_candidates):.2f}"

            return result
        except ImportError:
            return "pytesseract needed. Run: pip install pytesseract"
        except Exception as e:
            return f"Receipt scan error: {e}"

    def scan_business_card(self, frame) -> str:
        """Extract contact info from business card."""
        try:
            import cv2
            from PIL import Image
            import pytesseract

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            pil_img = Image.fromarray(gray)
            text = pytesseract.image_to_string(pil_img)

            # Extract structured info
            emails = re.findall(r'[\w.-]+@[\w.-]+\.\w+', text)
            phones = re.findall(r'[\+]?[\d\s-]{10,15}', text)
            urls = re.findall(r'https?://\S+|www\.\S+', text)

            result = "🪪 Business Card:\n"
            lines = [l.strip() for l in text.split("\n") if l.strip()]
            if lines:
                result += f"  Name (likely): {lines[0]}\n"
            if emails:
                result += f"  📧 Email: {', '.join(emails)}\n"
            if phones:
                result += f"  📱 Phone: {', '.join(p.strip() for p in phones[:3])}\n"
            if urls:
                result += f"  🌐 Website: {', '.join(urls[:2])}\n"
            result += f"\n📝 Full text:\n{text[:500]}"

            return result
        except ImportError:
            return "pytesseract needed. Run: pip install pytesseract"
        except Exception as e:
            return f"Card scan error: {e}"


# ══════════════════════════════════════════════════════════════
# ── SYSTEM INTELLIGENCE ──
# ══════════════════════════════════════════════════════════════

class SystemIntelligence:
    """Advanced system diagnostics, cleanup, optimization."""

    def __init__(self):
        logger.info("🔧 System Intelligence initialized")

    def storage_cleanup(self) -> str:
        """Find junk files and suggest cleanup."""
        junk_dirs = [
            os.path.expanduser("~/AppData/Local/Temp"),
            os.path.expanduser("~/AppData/Local/Microsoft/Windows/INetCache"),
            "C:\\Windows\\Temp",
        ]

        total_junk = 0
        details = []

        for d in junk_dirs:
            if os.path.isdir(d):
                size = 0
                count = 0
                try:
                    for root, dirs, files in os.walk(d):
                        for f in files:
                            try:
                                fp = os.path.join(root, f)
                                size += os.path.getsize(fp)
                                count += 1
                            except (OSError, PermissionError):
                                pass
                except Exception:
                    pass
                if size > 0:
                    mb = size / (1024 * 1024)
                    total_junk += mb
                    details.append(f"  📁 {os.path.basename(d)}: {mb:.1f} MB ({count} files)")

        # Check recycle bin size
        recycle = os.path.expanduser("~/AppData/Local/Microsoft/Windows/Explorer")

        result = f"🧹 Storage Cleanup Analysis:\n"
        result += "\n".join(details) if details else "  No junk found"
        result += f"\n\n💾 Total recoverable: {total_junk:.1f} MB"

        if total_junk > 100:
            result += "\n\n⚠️ 100MB+ junk! Boliye 'clean karo' to cleanup."

        return result

    def clean_temp(self) -> str:
        """Actually clean temp files."""
        temp_dir = os.path.expanduser("~/AppData/Local/Temp")
        cleaned = 0
        errors = 0

        if os.path.isdir(temp_dir):
            for item in os.listdir(temp_dir):
                path = os.path.join(temp_dir, item)
                try:
                    if os.path.isfile(path):
                        os.remove(path)
                        cleaned += 1
                    elif os.path.isdir(path):
                        shutil.rmtree(path, ignore_errors=True)
                        cleaned += 1
                except (PermissionError, OSError):
                    errors += 1

        return f"🧹 Cleaned {cleaned} items from Temp folder ({errors} locked/skipped)"

    def startup_optimize(self) -> str:
        """List startup programs and suggest which to disable."""
        result = "🚀 Startup Programs:\n"
        try:
            # Check registry-based startup
            import winreg
            startup_keys = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            ]

            programs = []
            for hive, key_path in startup_keys:
                try:
                    key = winreg.OpenKey(hive, key_path)
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            programs.append({"name": name, "path": value})
                            i += 1
                        except OSError:
                            break
                    winreg.CloseKey(key)
                except Exception:
                    pass

            if programs:
                for p in programs:
                    result += f"  ▸ {p['name']}\n"
                result += f"\n📊 Total: {len(programs)} startup programs"
                if len(programs) > 8:
                    result += "\n⚠️ Bahut zyada startup programs! PC slow hoga. Disable karo kuch."
            else:
                result += "  No startup programs found in registry."

        except ImportError:
            result += "  (winreg not available on this platform)"

        return result

    def network_diagnostics(self) -> str:
        """Run network speed test and diagnostics."""
        result = "🌐 Network Diagnostics:\n"

        # Check connectivity
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            result += "  ✅ Internet: Connected\n"
        except OSError:
            result += "  ❌ Internet: Disconnected\n"
            return result

        # DNS resolution test
        try:
            start = time.time()
            socket.getaddrinfo("google.com", 80)
            dns_time = (time.time() - start) * 1000
            result += f"  📡 DNS Resolution: {dns_time:.0f}ms"
            if dns_time > 100:
                result += " (slow!)"
            result += "\n"
        except Exception:
            result += "  ❌ DNS: Failed\n"

        # Ping test
        try:
            ping_result = subprocess.run(
                ["ping", "-n", "3", "8.8.8.8"],
                capture_output=True, text=True, timeout=10,
            )
            # Extract average time
            avg_match = re.search(r'Average\s*=\s*(\d+)ms', ping_result.stdout)
            if avg_match:
                avg_ping = int(avg_match.group(1))
                result += f"  📶 Ping: {avg_ping}ms"
                if avg_ping < 30:
                    result += " (excellent)"
                elif avg_ping < 100:
                    result += " (good)"
                else:
                    result += " (slow!)"
                result += "\n"
        except Exception:
            pass

        # Get IP info
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            result += f"  🏠 Local IP: {local_ip}\n"
        except Exception:
            pass

        # WiFi info
        try:
            wifi = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=5,
            )
            ssid_match = re.search(r'SSID\s+:\s+(.+)', wifi.stdout)
            signal_match = re.search(r'Signal\s+:\s+(\d+)%', wifi.stdout)
            speed_match = re.search(r'Receive rate.*?:\s+(\S+)', wifi.stdout)

            if ssid_match:
                result += f"  📶 WiFi: {ssid_match.group(1).strip()}\n"
            if signal_match:
                signal = int(signal_match.group(1))
                result += f"  📊 Signal: {signal}%"
                if signal < 50:
                    result += " (weak — move closer to router)"
                result += "\n"
            if speed_match:
                result += f"  ⚡ Speed: {speed_match.group(1)} Mbps\n"
        except Exception:
            pass

        return result

    def battery_info(self) -> str:
        """Battery optimization suggestions."""
        try:
            import psutil
            battery = psutil.sensors_battery()
            if not battery:
                return "🔋 No battery detected (desktop PC)."

            result = f"🔋 Battery Status:\n"
            result += f"  Level: {battery.percent}%\n"
            result += f"  Charging: {'⚡ Yes' if battery.power_plugged else '🔌 No'}\n"

            if battery.secsleft > 0 and battery.secsleft != -1:
                hours = battery.secsleft // 3600
                mins = (battery.secsleft % 3600) // 60
                result += f"  Time left: {hours}h {mins}m\n"

            # Suggestions
            suggestions = []
            if battery.percent < 20 and not battery.power_plugged:
                suggestions.append("⚠️ Battery low! Charger lagao.")
            if battery.percent > 80 and battery.power_plugged:
                suggestions.append("💡 80% se upar charge hai — charger nikal sakte ho (battery health ke liye)")

            # Power plan check
            try:
                pp = subprocess.run(
                    ["powercfg", "/getactivescheme"],
                    capture_output=True, text=True, timeout=5,
                )
                result += f"  Power Plan: {pp.stdout.strip().split('(')[-1].rstrip(')')}\n"
            except Exception:
                pass

            if suggestions:
                result += "\n" + "\n".join(suggestions)

            return result
        except ImportError:
            return "psutil not installed."

    def error_log_analysis(self) -> str:
        """Analyze recent Windows error logs."""
        result = "📋 Recent System Errors:\n"
        try:
            # Get recent application errors from Event Log
            ps_cmd = (
                "Get-EventLog -LogName Application -EntryType Error -Newest 10 "
                "| Select-Object TimeGenerated, Source, Message "
                "| Format-List"
            )
            proc = subprocess.run(
                ["powershell", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=15,
            )
            if proc.stdout.strip():
                lines = proc.stdout.strip().split("\n")[:30]
                result += "\n".join(f"  {l.strip()}" for l in lines if l.strip())
            else:
                result += "  No recent errors found ✅"
        except Exception as e:
            result += f"  Could not read event log: {e}"

        return result

    def disk_health(self) -> str:
        """Check disk health and space."""
        try:
            import psutil
            result = "💽 Disk Health:\n"
            for part in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    total_gb = usage.total / (1024 ** 3)
                    used_gb = usage.used / (1024 ** 3)
                    free_gb = usage.free / (1024 ** 3)
                    pct = usage.percent
                    warning = " ⚠️ Almost full!" if pct > 90 else ""
                    result += f"  {part.device} — {used_gb:.1f}/{total_gb:.1f} GB ({pct}% used, {free_gb:.1f} GB free){warning}\n"
                except Exception:
                    pass
            return result
        except ImportError:
            return "psutil needed."


# ══════════════════════════════════════════════════════════════
# ── SOCIAL INTELLIGENCE ──
# ══════════════════════════════════════════════════════════════

class SocialIntelligence:
    """Smart reply generation, email drafting, contact memory."""

    def __init__(self):
        self._contacts = self._load_contacts()
        logger.info("💬 Social Intelligence initialized")

    def _load_contacts(self) -> dict:
        path = os.path.join(DATA_DIR, "contacts.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_contacts(self):
        path = os.path.join(DATA_DIR, "contacts.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._contacts, f, indent=2, ensure_ascii=False)

    def save_contact(self, name: str, phone: str = "", email: str = "", notes: str = "") -> str:
        """Save a contact."""
        self._contacts[name.lower()] = {
            "name": name,
            "phone": phone,
            "email": email,
            "notes": notes,
            "saved": datetime.now().isoformat(),
        }
        self._save_contacts()
        return f"📇 Contact saved: {name}"

    def find_contact(self, query: str) -> str:
        """Search contacts."""
        query = query.lower()
        results = []
        for key, contact in self._contacts.items():
            if query in key or query in contact.get("phone", "") or query in contact.get("email", ""):
                results.append(
                    f"  👤 {contact['name']}\n"
                    f"     📱 {contact.get('phone', 'N/A')}\n"
                    f"     📧 {contact.get('email', 'N/A')}"
                )
        if results:
            return "📇 Contacts found:\n" + "\n".join(results)
        return f"'{query}' se matching koi contact nahi mila."

    def draft_email(self, tone: str, subject: str, details: str = "") -> str:
        """Generate email draft prompt for LLM."""
        return (
            f"📧 Draft a {tone} email:\n"
            f"Subject: {subject}\n"
            f"Details: {details}\n"
            f"Tone: {tone} (formal/casual/friendly/professional)\n"
            f"Generate a complete email with greeting, body, and sign-off."
        )

    def smart_reply(self, message: str, tone: str = "polite") -> str:
        """Generate smart reply prompt for LLM."""
        return (
            f"💬 Generate a {tone} reply to this message:\n"
            f"Message: \"{message}\"\n"
            f"Response should be in Hinglish, {tone} tone, concise."
        )

    def generate_caption(self, context: str, platform: str = "instagram") -> str:
        """Generate social media caption prompt for LLM."""
        return (
            f"📸 Generate a {platform} caption:\n"
            f"Context: {context}\n"
            f"Include relevant hashtags and emojis.\n"
            f"Make it engaging and trendy."
        )

    def meeting_summary(self, notes: str) -> str:
        """Summarize meeting notes prompt for LLM."""
        return (
            f"📋 Summarize these meeting notes:\n"
            f"{notes}\n\n"
            f"Format: Key decisions, action items, next steps."
        )


# ══════════════════════════════════════════════════════════════
# ── NATURAL CONVERSATION ENGINE ──
# ══════════════════════════════════════════════════════════════

class ConversationEngine:
    """Enhanced conversation with stories, jokes, personality evolution."""

    def __init__(self):
        self._personality_data = self._load_personality()
        logger.info("🧠 Conversation Engine initialized")

    def _load_personality(self) -> dict:
        path = os.path.join(DATA_DIR, "personality_evolution.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "conversations": 0,
            "favorite_topics": {},
            "humor_level": 5,
            "formality": 3,
            "first_interaction": datetime.now().isoformat(),
        }

    def _save_personality(self):
        path = os.path.join(DATA_DIR, "personality_evolution.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._personality_data, f, indent=2)

    def evolve(self, topic: str):
        """Track conversation topics for personality evolution."""
        self._personality_data["conversations"] += 1
        topics = self._personality_data.get("favorite_topics", {})
        topics[topic] = topics.get(topic, 0) + 1
        self._personality_data["favorite_topics"] = topics
        self._save_personality()

    def get_personality_info(self) -> str:
        """Show personality evolution stats."""
        p = self._personality_data
        total = p.get("conversations", 0)
        topics = p.get("favorite_topics", {})
        top_topics = sorted(topics.items(), key=lambda x: x[1], reverse=True)[:5]

        first = p.get("first_interaction", "unknown")
        try:
            days = (datetime.now() - datetime.fromisoformat(first)).days
        except Exception:
            days = 0

        result = f"🧠 JARVIS Personality Evolution:\n"
        result += f"  Days together: {days}\n"
        result += f"  Conversations: {total}\n"
        if top_topics:
            result += f"  Top topics: {', '.join(f'{t[0]}({t[1]})' for t in top_topics)}\n"

        return result

    def generate_story(self, theme: str = "") -> str:
        """Generate story prompt for LLM."""
        return (
            f"📖 Ek chhoti si kahani sunao Hinglish mein:\n"
            f"Theme: {theme if theme else 'random interesting topic'}\n"
            f"Style: Engaging, suspenseful, with a twist ending.\n"
            f"Length: 200-300 words. Tell it like a friend."
        )

    def generate_joke(self, context: str = "") -> str:
        """Generate joke prompt for LLM."""
        return (
            f"😂 Ek joke sunao:\n"
            f"Context: {context if context else 'tech/programming humor'}\n"
            f"Language: Hinglish.\n"
            f"Make it genuinely funny, not cringe."
        )
