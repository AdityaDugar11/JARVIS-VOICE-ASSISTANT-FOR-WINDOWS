"""
JARVIS GOAT — Phase 8: Self-Improvement Engine
JARVIS can read, modify, and extend its own code files.
All changes require owner confirmation + auto-backup.
"""

import os
import shutil
import json
import difflib
from datetime import datetime
from pathlib import Path
from typing import Optional

from utils.logger import logger

# JARVIS root directory
JARVIS_ROOT = Path(__file__).parent.parent
BACKUP_DIR = JARVIS_ROOT / "data" / "code_backups"
EDIT_LOG = JARVIS_ROOT / "data" / "code_edits.json"

BACKUP_DIR.mkdir(parents=True, exist_ok=True)

# Files that JARVIS is ALLOWED to edit (safety whitelist)
EDITABLE_PATHS = [
    "tools/",
    "brain/personality.py",
    "config.py",
    "FEATURES.md",
    "JARVIS_GOD_FEATURES.md",
]

# Files that JARVIS must NEVER touch (safety blacklist)
PROTECTED_FILES = [
    "tools/self_improver.py",  # Can't modify itself
    "security/",               # Never touch security
    "ui/dashboard.py",         # Don't break the UI
]

# Maximum lines to modify in one edit
MAX_EDIT_LINES = 100


class SelfImprover:
    """
    Allows JARVIS to read and modify its own code files.
    
    Safety features:
    - Auto-backup before every edit
    - Owner confirmation required for all changes
    - Whitelist/blacklist of editable files
    - Diff preview before applying
    - One-click revert to backup
    - Edit history with timestamps
    """

    def __init__(self):
        self._ollama = None
        self._speak = None
        self._confirm_fn = None  # Callback to request user confirmation
        self._edit_history = self._load_history()
        logger.info("Self-Improvement Engine initialized")

    def set_ollama(self, ollama):
        self._ollama = ollama

    def set_speak(self, speak_fn):
        self._speak = speak_fn

    def set_confirm(self, confirm_fn):
        """Set confirmation callback: async fn(description) -> bool"""
        self._confirm_fn = confirm_fn

    def _load_history(self) -> list:
        if EDIT_LOG.exists():
            try:
                with open(EDIT_LOG, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def _save_history(self):
        try:
            with open(EDIT_LOG, 'w', encoding='utf-8') as f:
                json.dump(self._edit_history[-200:], f, indent=2, default=str)
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    # ── SAFETY CHECKS ──
    # ══════════════════════════════════════════════════════════
    def _is_editable(self, rel_path: str) -> bool:
        """Check if a file is in the editable whitelist."""
        rel_path = rel_path.replace("\\", "/")
        
        # Check blacklist first
        for blocked in PROTECTED_FILES:
            if rel_path.startswith(blocked) or rel_path == blocked:
                return False

        # Check whitelist
        for allowed in EDITABLE_PATHS:
            if rel_path.startswith(allowed) or rel_path == allowed:
                return True

        return False

    def _resolve_path(self, file_path: str) -> Optional[Path]:
        """Resolve a file path relative to JARVIS root."""
        # If absolute, make relative
        path = Path(file_path)
        if path.is_absolute():
            try:
                rel = path.relative_to(JARVIS_ROOT)
                return JARVIS_ROOT / rel
            except ValueError:
                return None
        else:
            return JARVIS_ROOT / file_path

    def _create_backup(self, file_path: Path) -> str:
        """Create a timestamped backup of a file before editing."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        rel_path = file_path.relative_to(JARVIS_ROOT)
        backup_name = f"{rel_path.stem}_{timestamp}{rel_path.suffix}"
        backup_subdir = BACKUP_DIR / rel_path.parent
        backup_subdir.mkdir(parents=True, exist_ok=True)
        backup_path = backup_subdir / backup_name

        shutil.copy2(str(file_path), str(backup_path))
        logger.info(f"Backup created: {backup_path}")
        return str(backup_path)

    # ══════════════════════════════════════════════════════════
    # ── READ CODE ──
    # ══════════════════════════════════════════════════════════
    def read_file(self, file_path: str) -> str:
        """Read a JARVIS source file."""
        resolved = self._resolve_path(file_path)
        if not resolved:
            return f"File path invalid: {file_path}"
        if not resolved.exists():
            return f"File not found: {file_path}"

        try:
            with open(resolved, 'r', encoding='utf-8') as f:
                content = f.read()

            lines = content.split('\n')
            return (
                f"📄 {file_path}\n"
                f"  Lines: {len(lines)}\n"
                f"  Size: {len(content)} bytes\n\n"
                f"```python\n{content[:3000]}\n```"
                + (f"\n... (truncated, {len(lines)} total lines)" if len(content) > 3000 else "")
            )
        except Exception as e:
            return f"Read error: {e}"

    def list_files(self, directory: str = "") -> str:
        """List JARVIS source files."""
        target = JARVIS_ROOT / directory if directory else JARVIS_ROOT
        if not target.exists():
            return f"Directory not found: {directory}"

        lines = [f"📁 JARVIS Files ({directory or 'root'}):"]
        
        py_files = sorted(target.rglob("*.py"))
        for f in py_files[:50]:
            rel = f.relative_to(JARVIS_ROOT)
            editable = "✏️" if self._is_editable(str(rel)) else "🔒"
            size = f.stat().st_size
            lines.append(f"  {editable} {rel} ({size} bytes)")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── MODIFY CODE (with LLM) ──
    # ══════════════════════════════════════════════════════════
    async def edit_code(self, file_path: str, instruction: str) -> str:
        """
        Edit a JARVIS source file using LLM.
        
        Process:
        1. Read current file
        2. Send to LLM with edit instruction
        3. Show diff to user
        4. Wait for confirmation
        5. Create backup
        6. Apply changes
        """
        if not self._ollama:
            return "LLM not available for code editing."

        # Resolve and validate
        resolved = self._resolve_path(file_path)
        if not resolved or not resolved.exists():
            return f"File not found: {file_path}"

        rel_path = str(resolved.relative_to(JARVIS_ROOT)).replace("\\", "/")
        if not self._is_editable(rel_path):
            return (
                f"🔒 '{rel_path}' is protected and cannot be edited.\n"
                f"Editable paths: {', '.join(EDITABLE_PATHS)}"
            )

        # Read current content
        try:
            with open(resolved, 'r', encoding='utf-8') as f:
                current_content = f.read()
        except Exception as e:
            return f"File read error: {e}"

        current_lines = current_content.split('\n')
        if len(current_lines) > 500:
            return (
                f"File too large ({len(current_lines)} lines). "
                f"Use edit_code_section to modify a specific section."
            )

        # Ask LLM to generate the edit
        edit_prompt = f"""You are editing a Python source file for JARVIS AI assistant.

FILE: {rel_path}
CURRENT CONTENT:
```python
{current_content}
```

INSTRUCTION: {instruction}

Output ONLY the complete modified file content. Do not include markdown code fences.
Preserve all existing code that is not related to the instruction.
Make the minimum changes needed to fulfill the instruction."""

        if self._speak:
            await self._speak(f"Code edit plan kar raha hoon: {instruction}")

        new_content = await self._ollama.chat(
            messages=[{"role": "user", "content": edit_prompt}],
            system_prompt="You are an expert Python developer. Output ONLY the modified file content, nothing else. No markdown fences.",
        )

        if not new_content:
            return "LLM se code generate nahi ho paaya."

        # Clean up LLM output (remove markdown fences if present)
        new_content = new_content.strip()
        if new_content.startswith("```"):
            lines = new_content.split("\n")
            # Remove first and last fence lines
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            new_content = "\n".join(lines)

        # Generate diff
        diff = self._generate_diff(current_content, new_content, rel_path)

        if not diff.strip():
            return "No changes needed — file already matches the instruction."

        # Show diff and ask for confirmation
        preview = (
            f"📝 Proposed edit for `{rel_path}`:\n"
            f"  Instruction: {instruction}\n\n"
            f"```diff\n{diff[:2000]}\n```\n\n"
            f"⚠️ Boss, ye changes apply karun? Say 'haan' to confirm or 'nahi' to cancel."
        )

        # Store pending edit for confirmation
        self._pending_edit = {
            "file": str(resolved),
            "rel_path": rel_path,
            "instruction": instruction,
            "original": current_content,
            "new_content": new_content,
            "diff": diff,
            "timestamp": datetime.now().isoformat(),
        }

        return preview

    async def confirm_edit(self) -> str:
        """Apply the pending code edit after user confirmation."""
        if not hasattr(self, '_pending_edit') or not self._pending_edit:
            return "Koi pending edit nahi hai."

        edit = self._pending_edit
        resolved = Path(edit["file"])
        rel_path = edit["rel_path"]

        try:
            # Create backup
            backup_path = self._create_backup(resolved)

            # Apply the edit
            with open(resolved, 'w', encoding='utf-8') as f:
                f.write(edit["new_content"])

            # Log the edit
            record = {
                "file": rel_path,
                "instruction": edit["instruction"],
                "timestamp": edit["timestamp"],
                "backup": backup_path,
                "diff_lines": len(edit["diff"].split("\n")),
            }
            self._edit_history.append(record)
            self._save_history()

            self._pending_edit = None

            logger.info(f"Code edit applied: {rel_path}")

            if self._speak:
                await self._speak(f"Code edit apply ho gaya {rel_path} mein. Backup bhi le liya hai.")

            return (
                f"✅ Code edit applied!\n"
                f"  File: {rel_path}\n"
                f"  Backup: {backup_path}\n"
                f"  Instruction: {edit['instruction']}\n\n"
                f"⚠️ Restart JARVIS to load the changes."
            )

        except Exception as e:
            return f"Edit apply karne mein error: {e}"

    def cancel_edit(self) -> str:
        """Cancel the pending code edit."""
        if hasattr(self, '_pending_edit') and self._pending_edit:
            self._pending_edit = None
            return "✅ Edit cancelled."
        return "Koi pending edit nahi hai."

    # ══════════════════════════════════════════════════════════
    # ── EDIT SPECIFIC SECTION ──
    # ══════════════════════════════════════════════════════════
    async def edit_code_section(self, file_path: str, instruction: str,
                                 start_line: int, end_line: int) -> str:
        """Edit a specific section of a file (for large files)."""
        if not self._ollama:
            return "LLM not available."

        resolved = self._resolve_path(file_path)
        if not resolved or not resolved.exists():
            return f"File not found: {file_path}"

        rel_path = str(resolved.relative_to(JARVIS_ROOT)).replace("\\", "/")
        if not self._is_editable(rel_path):
            return f"🔒 '{rel_path}' is protected."

        try:
            with open(resolved, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
        except Exception as e:
            return f"Read error: {e}"

        # Validate line range
        total = len(all_lines)
        start_line = max(1, start_line)
        end_line = min(total, end_line)

        if end_line - start_line > MAX_EDIT_LINES:
            return f"Too many lines ({end_line - start_line}). Max: {MAX_EDIT_LINES}."

        section = "".join(all_lines[start_line - 1:end_line])

        edit_prompt = f"""Edit this section of {rel_path} (lines {start_line}-{end_line}).

CURRENT SECTION:
```python
{section}
```

INSTRUCTION: {instruction}

Output ONLY the modified section content. No markdown fences."""

        new_section = await self._ollama.chat(
            messages=[{"role": "user", "content": edit_prompt}],
            system_prompt="Expert Python developer. Output ONLY the modified code section.",
        )

        if not new_section:
            return "LLM se code generate nahi ho paaya."

        new_section = new_section.strip()
        if new_section.startswith("```"):
            lines = new_section.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            new_section = "\n".join(lines)

        # Build full new content
        new_lines = all_lines[:start_line - 1] + [new_section + "\n"] + all_lines[end_line:]
        new_content = "".join(new_lines)
        original_content = "".join(all_lines)

        diff = self._generate_diff(original_content, new_content, rel_path)

        self._pending_edit = {
            "file": str(resolved),
            "rel_path": rel_path,
            "instruction": instruction,
            "original": original_content,
            "new_content": new_content,
            "diff": diff,
            "timestamp": datetime.now().isoformat(),
        }

        return (
            f"📝 Proposed edit for `{rel_path}` (lines {start_line}-{end_line}):\n\n"
            f"```diff\n{diff[:2000]}\n```\n\n"
            f"⚠️ Boss, ye changes apply karun? Say 'haan' / 'confirm edit'"
        )

    # ══════════════════════════════════════════════════════════
    # ── ADD NEW CODE ──
    # ══════════════════════════════════════════════════════════
    async def add_feature(self, file_path: str, feature_description: str) -> str:
        """Add a new feature/function to a file using LLM."""
        if not self._ollama:
            return "LLM not available."

        resolved = self._resolve_path(file_path)
        if not resolved or not resolved.exists():
            return f"File not found: {file_path}"

        rel_path = str(resolved.relative_to(JARVIS_ROOT)).replace("\\", "/")
        if not self._is_editable(rel_path):
            return f"🔒 '{rel_path}' is protected."

        try:
            with open(resolved, 'r', encoding='utf-8') as f:
                current = f.read()
        except Exception as e:
            return f"Read error: {e}"

        prompt = f"""Add a new feature to this JARVIS source file.

FILE: {rel_path}
CURRENT CODE (last 100 lines):
```python
{''.join(current.split(chr(10))[-100:])}
```

NEW FEATURE TO ADD: {feature_description}

Generate ONLY the new code to APPEND to the file. No existing code, no markdown fences.
Include proper imports at the top if needed (they'll be added separately)."""

        new_code = await self._ollama.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="Expert Python developer. Output ONLY new code to append.",
        )

        if not new_code:
            return "Feature code generate nahi ho paaya."

        new_code = new_code.strip()
        if new_code.startswith("```"):
            lines = new_code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            new_code = "\n".join(lines)

        new_content = current.rstrip() + "\n\n" + new_code + "\n"
        diff = self._generate_diff(current, new_content, rel_path)

        self._pending_edit = {
            "file": str(resolved),
            "rel_path": rel_path,
            "instruction": f"Add feature: {feature_description}",
            "original": current,
            "new_content": new_content,
            "diff": diff,
            "timestamp": datetime.now().isoformat(),
        }

        return (
            f"📝 New feature for `{rel_path}`:\n\n"
            f"```diff\n{diff[:2000]}\n```\n\n"
            f"⚠️ Confirm karo to apply."
        )

    # ══════════════════════════════════════════════════════════
    # ── REVERT ──
    # ══════════════════════════════════════════════════════════
    def revert_last_edit(self) -> str:
        """Revert the most recent code edit from backup."""
        if not self._edit_history:
            return "Koi edit history nahi hai to revert."

        last = self._edit_history[-1]
        backup_path = Path(last.get("backup", ""))
        target = JARVIS_ROOT / last["file"]

        if not backup_path.exists():
            return f"Backup file not found: {backup_path}"

        try:
            shutil.copy2(str(backup_path), str(target))
            self._edit_history.pop()
            self._save_history()
            logger.info(f"Reverted {last['file']} from backup")
            return (
                f"✅ Reverted `{last['file']}` to backup!\n"
                f"  Backup: {backup_path}\n"
                f"  ⚠️ Restart JARVIS to load the reverted code."
            )
        except Exception as e:
            return f"Revert error: {e}"

    def list_backups(self) -> str:
        """List all code backups."""
        if not BACKUP_DIR.exists():
            return "No backups found."

        backups = sorted(BACKUP_DIR.rglob("*"), reverse=True)
        backups = [b for b in backups if b.is_file()]

        if not backups:
            return "No backups found."

        lines = ["📦 Code Backups:"]
        for b in backups[:20]:
            rel = b.relative_to(BACKUP_DIR)
            size = b.stat().st_size
            lines.append(f"  📄 {rel} ({size} bytes)")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── HELPERS ──
    # ══════════════════════════════════════════════════════════
    def _generate_diff(self, old: str, new: str, filename: str) -> str:
        """Generate a unified diff between old and new content."""
        old_lines = old.splitlines(keepends=True)
        new_lines = new.splitlines(keepends=True)

        diff = difflib.unified_diff(
            old_lines, new_lines,
            fromfile=f"a/{filename}",
            tofile=f"b/{filename}",
            lineterm="",
        )
        return "\n".join(diff)

    def get_edit_history(self, count: int = 10) -> str:
        """Get recent code edit history."""
        if not self._edit_history:
            return "Koi edit history nahi hai."

        lines = [f"📝 Code Edit History ({min(count, len(self._edit_history))}):"]
        for edit in self._edit_history[-count:]:
            lines.append(
                f"  📄 {edit['file']}\n"
                f"      {edit['instruction'][:60]}\n"
                f"      {edit['timestamp'][:16]}"
            )
        return "\n".join(lines)

    def get_status(self) -> str:
        """Get self-improvement engine status."""
        pending = "Yes" if hasattr(self, '_pending_edit') and self._pending_edit else "No"
        backups = len(list(BACKUP_DIR.rglob("*"))) if BACKUP_DIR.exists() else 0
        return (
            f"🧠 Self-Improvement Status:\n"
            f"  Total edits: {len(self._edit_history)}\n"
            f"  Pending edit: {pending}\n"
            f"  Backups: {backups}\n"
            f"  Editable paths: {', '.join(EDITABLE_PATHS)}"
        )
