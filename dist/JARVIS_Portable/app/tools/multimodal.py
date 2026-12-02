"""
JARVIS GOAT — Phase 5: Multi-Modal Communication
Advanced voice modes, multi-app launch + window splits,
smart file search, file summarization, and communication hub.
"""

import asyncio
import glob
import json
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple

from utils.logger import logger

try:
    import pyautogui
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    import pyperclip
    _PYPERCLIP = True
except ImportError:
    _PYPERCLIP = False


# ── Personality Modes ────────────────────────────────────────
PERSONALITY_MODES = {
    "professional": {
        "name": "Professional JARVIS",
        "tone": (
            "You are in PROFESSIONAL mode. Respond formally, concisely, and precisely. "
            "No jokes, no Hinglish. Use clean English. Be direct and efficient. "
            "Address the user as 'Sir' instead of 'Boss'."
        ),
    },
    "friendly": {
        "name": "Friendly JARVIS",
        "tone": (
            "You are in FRIENDLY mode. Be super casual, use lots of Hinglish, "
            "crack jokes, use bro language. Be playful and fun. "
            "Address the user as 'Bhai' or 'Boss'."
        ),
    },
    "teacher": {
        "name": "Teacher JARVIS",
        "tone": (
            "You are in TEACHER mode. Be patient, thorough, and educational. "
            "Explain concepts step by step. Use analogies and examples. "
            "Ask follow-up questions to check understanding. "
            "Address the user as 'Student Boss' or just 'Boss'."
        ),
    },
    "emergency": {
        "name": "Emergency JARVIS",
        "tone": (
            "You are in EMERGENCY mode. Be extremely quick and direct. "
            "No pleasantries. Short commands. Maximum 1-2 sentences. "
            "Focus only on the most critical information."
        ),
    },
}

# ── Window Split Positions ────────────────────────────────────
# position_name -> (Win key combo sequence)
SPLIT_POSITIONS = {
    "left":          [("win", "left")],
    "right":         [("win", "right")],
    "top_left":      [("win", "left"), ("win", "up")],
    "bottom_left":   [("win", "left"), ("win", "down")],
    "top_right":     [("win", "right"), ("win", "up")],
    "bottom_right":  [("win", "right"), ("win", "down")],
    "maximize":      [("win", "up")],
    "minimize":      [("win", "down")],
}

# ── App Name Aliases ──────────────────────────────────────────
APP_ALIASES = {
    "vs code": "code", "vscode": "code", "visual studio code": "code",
    "chrome": "chrome", "google chrome": "chrome",
    "file explorer": "explorer", "explorer": "explorer", "files": "explorer",
    "notepad": "notepad", "word": "winword",
    "excel": "excel", "powerpoint": "powerpnt",
    "terminal": "wt", "cmd": "cmd", "powershell": "powershell",
    "edge": "msedge", "microsoft edge": "msedge",
    "firefox": "firefox", "discord": "discord",
    "spotify": "spotify", "slack": "slack", "teams": "teams",
    "settings": "ms-settings:", "calculator": "calc",
    "paint": "mspaint", "task manager": "taskmgr",
    "snipping tool": "snippingtool", "control panel": "control",
    "store": "ms-windows-store:", "microsoft store": "ms-windows-store:",
    "telegram": "telegram", "whatsapp": "whatsapp",
    "obs": "obs64", "vlc": "vlc", "zoom": "zoom",
}

# ── Common file search drives ────────────────────────────────
SEARCH_DRIVES = ["C:\\", "D:\\", "E:\\", "F:\\"]
SEARCH_PRIORITY_DIRS = [
    os.path.expanduser("~\\Desktop"),
    os.path.expanduser("~\\Documents"),
    os.path.expanduser("~\\Downloads"),
    os.path.expanduser("~\\OneDrive"),
    os.path.expanduser("~\\OneDrive\\Desktop"),
]


class MultiModalEngine:
    """
    Phase 5: Multi-Modal Communication Engine.
    Handles multi-app launching, window arrangement, file search,
    personality modes, and communication features.
    """

    def __init__(self):
        self._current_mode = "friendly"  # Default personality mode
        self._auto_reply_enabled = False
        self._auto_reply_message = "Boss busy hain, baad mein call karenge."
        self._whisper_mode = False

    # ══════════════════════════════════════════════════════════
    # ── MULTI-APP LAUNCH + SPLIT ──
    # ══════════════════════════════════════════════════════════
    async def multi_app_launch(self, apps: List[Dict[str, str]]) -> str:
        """
        Open multiple apps and arrange them in split positions.
        Uses subprocess for known apps (fast), Windows Search as fallback.
        """
        if not _PYAUTOGUI:
            return "pyautogui install karo: pip install pyautogui"

        # Direct-launch commands for known apps (no Windows Search needed)
        DIRECT_LAUNCH = {
            "code": "code", "chrome": "chrome", "explorer": "explorer",
            "notepad": "notepad", "winword": "winword", "excel": "excel",
            "powerpnt": "powerpnt", "wt": "wt", "cmd": "cmd",
            "powershell": "powershell", "msedge": "msedge", "firefox": "firefox",
            "discord": "discord", "spotify": "spotify", "slack": "slack",
            "teams": "teams", "calc": "calc", "mspaint": "mspaint",
            "taskmgr": "taskmgr", "snippingtool": "snippingtool",
            "control": "control",
        }

        # Apps that need os.startfile (URI schemes)
        START_APPS = {"ms-settings:", "ms-windows-store:"}

        results = []
        for i, entry in enumerate(apps):
            app_name = entry.get("app", "").strip()
            position = entry.get("position", "").strip().lower().replace(" ", "_")

            if not app_name:
                continue

            # Resolve alias
            search_name = APP_ALIASES.get(app_name.lower(), app_name.lower())
            logger.info(f"Multi-launch [{i+1}/{len(apps)}]: Opening '{app_name}' (resolved: '{search_name}')")

            # Step 1: Try direct subprocess launch
            launched = False
            if search_name in DIRECT_LAUNCH:
                try:
                    subprocess.Popen(
                        [DIRECT_LAUNCH[search_name]],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=0x08000000  # CREATE_NO_WINDOW
                    )
                    launched = True
                    await asyncio.sleep(2)
                except FileNotFoundError:
                    pass  # Fall through to Windows Search
                except Exception as e:
                    logger.warning(f"Direct launch failed for {search_name}: {e}")

            if search_name in START_APPS and not launched:
                try:
                    os.startfile(search_name)
                    launched = True
                    await asyncio.sleep(2)
                except Exception:
                    pass

            # Step 2: Fallback — Windows Search (only for short, clean names)
            if not launched:
                # Validate: don't type sentences into search
                if len(search_name) > 25:
                    results.append(f"❌ '{app_name}' — name too long, skipping")
                    continue
                try:
                    pyautogui.press('win')
                    await asyncio.sleep(0.8)
                    pyautogui.typewrite(search_name, interval=0.04)
                    await asyncio.sleep(1.0)
                    pyautogui.press('enter')
                    await asyncio.sleep(2.5)
                except Exception as e:
                    results.append(f"❌ {app_name}: {e}")
                    continue

            results.append(f"✅ {app_name} opened")

            # Step 3: Snap to position
            if position and position in SPLIT_POSITIONS:
                try:
                    for keys in SPLIT_POSITIONS[position]:
                        pyautogui.hotkey(*keys)
                        await asyncio.sleep(0.4)
                    # Press Escape to dismiss snap assist suggestions
                    pyautogui.press('escape')
                    await asyncio.sleep(0.3)
                    results[-1] += f" → {position.replace('_', ' ')}"
                except Exception as e:
                    logger.warning(f"Snap error for {app_name}: {e}")

        return "🖥️ Multi-launch complete:\n" + "\n".join(results)

    async def open_and_split(self, command_text: str) -> str:
        """
        Parse natural language OR structured command to open + split apps.
        
        Supports formats:
          Structured:  "vscode:left, chrome:top_right, store:bottom_right"
          Natural:     "vs code ko left, chrome ko top right, explorer ko bottom right"
          Mixed:       "open chrome and notepad side by side"
        """
        text = command_text.strip()
        app_list = []

        # ── Format 1: Structured "app:position" (from improved LLM prompt) ──
        if ':' in text and not text.startswith('http'):
            parts = re.split(r'[,;]+', text)
            for part in parts:
                part = part.strip()
                if ':' in part:
                    app_raw, pos_raw = part.rsplit(':', 1)
                    app_name = app_raw.strip().lower()
                    position = pos_raw.strip().lower().replace(' ', '_')
                    # Clean up
                    for w in ['open', 'snap', 'put']:
                        app_name = app_name.replace(w, '').strip()
                    if app_name and position in SPLIT_POSITIONS:
                        app_list.append({"app": app_name, "position": position})
                    elif app_name:
                        app_list.append({"app": app_name, "position": ""})

        # ── Format 2: Natural language parsing ──
        if not app_list:
            text_lower = text.lower()

            # Position keywords (longest first to avoid partial matches)
            position_keywords = {
                "top left": "top_left", "top right": "top_right",
                "bottom left": "bottom_left", "bottom right": "bottom_right",
                "upar left": "top_left", "upar right": "top_right",
                "niche left": "bottom_left", "niche right": "bottom_right",
                "left side": "left", "right side": "right",
                "left": "left", "right": "right",
                "maximize": "maximize", "full screen": "maximize",
            }

            # Build a list of all known app names (longest first)
            all_app_names = sorted(APP_ALIASES.keys(), key=len, reverse=True)

            # Find all apps mentioned in the text
            found_apps = []
            temp_text = text_lower
            for name in all_app_names:
                if name in temp_text:
                    found_apps.append(name)
                    # Remove to avoid double-matching (e.g. "vs code" vs "code")
                    temp_text = temp_text.replace(name, '§', 1)

            if not found_apps:
                # Try splitting on common delimiters
                segments = re.split(r'[,;.]+|\band\b|\baur\b', text_lower)
                for seg in segments:
                    seg = seg.strip()
                    # Clean up noise words
                    for w in ['open', 'snap', 'split', 'ko', 'me', 'mein', 'pe',
                              'par', 'kar', 'karo', 'do', 'khol', 'kholo', 'ke',
                              'rakh', 'rakho', 'to', 'the', 'put', 'on']:
                        seg = re.sub(r'\b' + w + r'\b', '', seg).strip()
                    seg = seg.strip(' ,.!-')
                    if seg and len(seg) < 25:
                        found_apps.append(seg)

            # For each found app, find its associated position
            for app_name in found_apps:
                position = ""
                # Look for position near the app name mention
                # Check patterns like "app ko position", "snap app to position"
                for kw, pos in sorted(position_keywords.items(),
                                       key=lambda x: -len(x[0])):
                    # Pattern: "app ... position" or "position ... app"
                    pattern = rf'{re.escape(app_name)}[^,;.]*?\b{re.escape(kw)}\b'
                    pattern2 = rf'\b{re.escape(kw)}\b[^,;.]*?{re.escape(app_name)}'
                    # Also: "snap app to position"
                    pattern3 = rf'snap\s+{re.escape(app_name)}\s+(?:to\s+)?{re.escape(kw)}'
                    if (re.search(pattern, text_lower) or
                        re.search(pattern2, text_lower) or
                        re.search(pattern3, text_lower)):
                        position = pos
                        break
                app_list.append({"app": app_name, "position": position})

        if not app_list:
            return "Kaunse apps kholne hain? Example: 'VS Code left, Chrome right'"

        # Default layouts if no position specified
        no_pos = [a for a in app_list if not a.get("position")]
        if len(no_pos) == len(app_list):
            if len(app_list) == 2:
                app_list[0]["position"] = "left"
                app_list[1]["position"] = "right"
            elif len(app_list) == 3:
                app_list[0]["position"] = "left"
                app_list[1]["position"] = "top_right"
                app_list[2]["position"] = "bottom_right"

        return await self.multi_app_launch(app_list)

    # ══════════════════════════════════════════════════════════
    # ── SMART FILE SEARCH ──
    # ══════════════════════════════════════════════════════════
    async def search_file(self, filename: str,
                          folder_hint: str = None,
                          open_file: bool = True) -> str:
        """
        Search for a file across folders, subfolders, and drives.
        Search order: hint folder → subfolders → priority dirs → all drives.
        
        Args:
            filename: Name of file to find (can be partial)
            folder_hint: Optional folder name hint (e.g., "Aditya folder")
            open_file: Whether to open the file after finding it
        """
        logger.info(f"Silent file search: '{filename}' (hint: {folder_hint})")

        found_path = None

        # Step 1: Search in hinted folder name
        if folder_hint:
            found_path = await self._search_in_hint_folder(filename, folder_hint)

        # Step 2: Search in priority directories
        if not found_path:
            for pdir in SEARCH_PRIORITY_DIRS:
                if os.path.isdir(pdir):
                    found_path = await self._recursive_search(filename, pdir, max_depth=5)
                    if found_path:
                        break

        # Step 3: Search across all drives (silently)
        if not found_path:
            for drive in SEARCH_DRIVES:
                if os.path.isdir(drive):
                    found_path = await self._recursive_search(
                        filename, drive, max_depth=4,
                        skip_dirs={"Windows", "Program Files", "Program Files (x86)",
                                   "$Recycle.Bin", "ProgramData", "AppData",
                                   "node_modules", ".git", "__pycache__", "venv"}
                    )
                    if found_path:
                        break

        if not found_path:
            return f"'{filename}' nahi mila, Boss. Poore system mein search kiya."

        if open_file:
            try:
                os.startfile(found_path)
                logger.info(f"Opened file: {found_path}")
                return f"✅ File mil gaya aur open kar diya:\n📄 {found_path}"
            except Exception as e:
                return f"File mila ({found_path}) but open nahi ho paya: {e}"
        else:
            return found_path

    async def summarize_file(self, filename: str, folder_hint: str = None,
                              ollama=None) -> str:
        """
        Find a file, read its content, and provide an AI summary.
        Does NOT open the file — just analyzes it.
        """
        # First find the file silently
        file_path = await self.search_file(
            filename, folder_hint=folder_hint, open_file=False
        )

        if file_path.startswith("'") or "nahi mila" in file_path:
            return file_path  # File not found

        ext = os.path.splitext(file_path)[1].lower()
        content = ""

        # Read file content based on type
        try:
            if ext in ('.txt', '.md', '.py', '.js', '.html', '.css', '.json',
                       '.csv', '.log', '.yaml', '.yml', '.xml', '.ini', '.cfg'):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()[:5000]  # First 5000 chars

            elif ext == '.pdf':
                content = await self._read_pdf(file_path)

            elif ext in ('.docx', '.doc'):
                content = await self._read_docx(file_path)

            elif ext in ('.jpg', '.jpeg', '.png', '.bmp', '.webp'):
                # Use vision model for images
                if ollama:
                    return await self._summarize_image(file_path, ollama)
                return f"📄 {os.path.basename(file_path)}: Image file hai. Vision model chahiye."

            elif ext in ('.xlsx', '.xls'):
                content = await self._read_excel(file_path)

            else:
                return (f"📄 {os.path.basename(file_path)}\n"
                        f"Type: {ext}\nSize: {os.path.getsize(file_path)} bytes\n"
                        f"Location: {file_path}\n"
                        f"Is file type ka summary support nahi hai abhi.")
        except Exception as e:
            return f"File read error: {e}"

        if not content:
            return f"📄 {os.path.basename(file_path)}: File empty ya unreadable hai."

        # Generate summary using LLM
        if ollama:
            try:
                summary_prompt = (
                    f"Summarize this file content in 3-5 concise bullet points in Hinglish. "
                    f"File: {os.path.basename(file_path)}\n\n"
                    f"Content:\n{content[:3000]}"
                )
                summary = await ollama.chat(
                    messages=[{"role": "user", "content": summary_prompt}],
                    system_prompt=(
                        "You are a helpful file summarizer. Give concise summaries "
                        "in Hinglish. No code blocks, no markdown formatting. "
                        "Just clean bullet points."
                    ),
                )
                return (
                    f"📄 Summary of {os.path.basename(file_path)}:\n"
                    f"📍 Location: {file_path}\n\n{summary}"
                )
            except Exception as e:
                logger.error(f"LLM summary error: {e}")

        # Fallback: simple summary
        word_count = len(content.split())
        line_count = content.count('\n')
        preview = content[:300].replace('\n', ' ')
        return (
            f"📄 {os.path.basename(file_path)}\n"
            f"📍 {file_path}\n"
            f"Words: {word_count} | Lines: {line_count}\n"
            f"Preview: {preview}..."
        )

    async def _search_in_hint_folder(self, filename: str,
                                      folder_hint: str) -> Optional[str]:
        """Search for a file in a folder matching the hint name."""
        hint = folder_hint.lower().strip()

        # Search in priority dirs for folder matching hint
        for base_dir in SEARCH_PRIORITY_DIRS + SEARCH_DRIVES:
            if not os.path.isdir(base_dir):
                continue
            try:
                for entry in os.scandir(base_dir):
                    if entry.is_dir() and hint in entry.name.lower():
                        result = await self._recursive_search(
                            filename, entry.path, max_depth=5
                        )
                        if result:
                            return result
            except (PermissionError, OSError):
                continue
        return None

    async def _recursive_search(self, filename: str, root: str,
                                 max_depth: int = 4,
                                 skip_dirs: set = None) -> Optional[str]:
        """Recursively search for a file. Returns first match."""
        filename_lower = filename.lower()
        skip = skip_dirs or set()

        try:
            for entry in os.scandir(root):
                try:
                    if entry.is_file():
                        if filename_lower in entry.name.lower():
                            return entry.path
                except (PermissionError, OSError):
                    continue

            if max_depth > 0:
                for entry in os.scandir(root):
                    try:
                        if entry.is_dir() and entry.name not in skip:
                            if not entry.name.startswith('.'):
                                result = await self._recursive_search(
                                    filename, entry.path,
                                    max_depth - 1, skip
                                )
                                if result:
                                    return result
                    except (PermissionError, OSError):
                        continue
        except (PermissionError, OSError):
            pass
        return None

    async def _read_pdf(self, path: str) -> str:
        """Read text from PDF file."""
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            text = ""
            for page in doc[:10]:  # First 10 pages
                text += page.get_text()
            doc.close()
            return text[:5000]
        except ImportError:
            pass

        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(path)
            text = ""
            for page in reader.pages[:10]:
                text += page.extract_text() or ""
            return text[:5000]
        except ImportError:
            return f"[PDF: {os.path.basename(path)} — install PyMuPDF or PyPDF2 for reading]"

    async def _read_docx(self, path: str) -> str:
        """Read text from DOCX file."""
        try:
            from docx import Document
            doc = Document(path)
            text = "\n".join(p.text for p in doc.paragraphs)
            return text[:5000]
        except ImportError:
            return f"[DOCX: {os.path.basename(path)} — install python-docx for reading]"

    async def _read_excel(self, path: str) -> str:
        """Read text from Excel file."""
        try:
            import openpyxl
            wb = openpyxl.load_workbook(path, read_only=True)
            text = ""
            for sheet in wb.sheetnames[:3]:
                ws = wb[sheet]
                text += f"\n--- Sheet: {sheet} ---\n"
                for row in ws.iter_rows(max_row=50, values_only=True):
                    text += " | ".join(str(c or "") for c in row) + "\n"
            wb.close()
            return text[:5000]
        except ImportError:
            return f"[Excel: {os.path.basename(path)} — install openpyxl for reading]"

    async def _summarize_image(self, path: str, ollama) -> str:
        """Summarize an image file using vision model."""
        import base64
        try:
            with open(path, 'rb') as f:
                img_b64 = base64.b64encode(f.read()).decode('utf-8')

            response = await ollama.chat(
                messages=[{
                    "role": "user",
                    "content": (
                        f"Describe this image in detail in Hinglish. "
                        f"File: {os.path.basename(path)}"
                    ),
                    "images": [img_b64],
                }],
                system_prompt="You describe images concisely in Hinglish.",
                model="qwen3-vl:235b-cloud",
            )
            return f"📸 {os.path.basename(path)}:\n{response}"
        except Exception as e:
            return f"Image analysis error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── PERSONALITY MODES ──
    # ══════════════════════════════════════════════════════════
    def set_personality_mode(self, mode: str) -> str:
        """Switch JARVIS personality mode."""
        mode_lower = mode.lower().strip()
        if mode_lower in PERSONALITY_MODES:
            self._current_mode = mode_lower
            info = PERSONALITY_MODES[mode_lower]
            logger.info(f"Personality mode: {info['name']}")
            return f"🎭 Mode switched to {info['name']}!"
        else:
            modes = ", ".join(PERSONALITY_MODES.keys())
            return f"Available modes: {modes}"

    def get_personality_context(self) -> str:
        """Get current personality mode context for LLM injection."""
        mode = PERSONALITY_MODES.get(self._current_mode)
        if mode and self._current_mode != "friendly":
            return f"\n[PERSONALITY MODE] {mode['tone']}"
        return ""

    def get_current_mode(self) -> str:
        """Get current personality mode name."""
        mode = PERSONALITY_MODES.get(self._current_mode, {})
        return mode.get("name", "Unknown")

    # ══════════════════════════════════════════════════════════
    # ── WHISPER MODE ──
    # ══════════════════════════════════════════════════════════
    def toggle_whisper_mode(self) -> str:
        """Toggle whisper/quiet mode."""
        self._whisper_mode = not self._whisper_mode
        if self._whisper_mode:
            return "🤫 Whisper mode ON — volume kam karke bolunga."
        return "🔊 Whisper mode OFF — normal volume pe bolunga."

    @property
    def is_whisper(self) -> bool:
        return self._whisper_mode

    # ══════════════════════════════════════════════════════════
    # ── AUTO-REPLY ──
    # ══════════════════════════════════════════════════════════
    def set_auto_reply(self, enabled: bool,
                       message: str = None) -> str:
        """Enable/disable auto-reply when busy."""
        self._auto_reply_enabled = enabled
        if message:
            self._auto_reply_message = message

        if enabled:
            return f"🤖 Auto-reply ON: '{self._auto_reply_message}'"
        return "🤖 Auto-reply OFF"

    def get_auto_reply(self) -> Optional[str]:
        """Get auto-reply message if enabled."""
        if self._auto_reply_enabled:
            return self._auto_reply_message
        return None

    # ══════════════════════════════════════════════════════════
    # ── REAL-TIME TRANSLATION ──
    # ══════════════════════════════════════════════════════════
    async def translate_text(self, text: str, target_lang: str,
                              ollama=None) -> str:
        """Translate text to target language using LLM."""
        if not ollama:
            return "Translation ke liye Ollama chahiye."

        prompt = (
            f"Translate the following text to {target_lang}. "
            f"Return ONLY the translation, nothing else:\n\n{text}"
        )
        try:
            result = await ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are a precise translator. Output only the translation.",
            )
            return f"🌐 Translation ({target_lang}):\n{result}"
        except Exception as e:
            return f"Translation error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── STATUS ──
    # ══════════════════════════════════════════════════════════
    def get_status(self) -> dict:
        """Get multi-modal engine status."""
        return {
            "personality_mode": self.get_current_mode(),
            "whisper_mode": self._whisper_mode,
            "auto_reply": self._auto_reply_enabled,
            "auto_reply_msg": self._auto_reply_message,
        }
