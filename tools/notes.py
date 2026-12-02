"""
JARVIS GOAT — Quick Notes
Save, retrieve, and list notes by voice.
Notes are stored in a simple JSON file.
"""

import os
import json
from datetime import datetime
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors

NOTES_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "notes.json")


def _load_notes() -> list:
    """Load notes from file."""
    try:
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []


def _save_notes(notes: list):
    """Save notes to file."""
    os.makedirs(os.path.dirname(NOTES_FILE), exist_ok=True)
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)


@handle_errors(user_message="Note save karne mein problem, Boss.")
async def save_note(content: str, title: str = None) -> str:
    """Save a new note."""
    notes = _load_notes()
    note = {
        "id": len(notes) + 1,
        "title": title or f"Note #{len(notes) + 1}",
        "content": content,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    notes.append(note)
    _save_notes(notes)
    logger.info(f"Note saved: {note['title']}")
    return f"Note save kar diya, Boss! Title: {note['title']}"


@handle_errors(user_message="Notes dikhane mein problem, Boss.")
async def list_notes() -> str:
    """List all saved notes."""
    notes = _load_notes()
    if not notes:
        return "Koi notes nahi hain abhi, Boss."

    lines = [f"Aapke {len(notes)} notes:"]
    for n in notes[-10:]:  # Show last 10
        lines.append(f"  {n['id']}. [{n['created']}] {n['title']}: {n['content'][:50]}")
    return "\n".join(lines)


@handle_errors(user_message="Note dhundne mein problem, Boss.")
async def search_notes(query: str) -> str:
    """Search notes by content or title."""
    notes = _load_notes()
    query_lower = query.lower()
    found = [n for n in notes if query_lower in n['content'].lower() or query_lower in n['title'].lower()]

    if not found:
        return f"'{query}' se related koi note nahi mila, Boss."

    lines = [f"{len(found)} note(s) mila:"]
    for n in found:
        lines.append(f"  {n['id']}. {n['title']}: {n['content'][:80]}")
    return "\n".join(lines)


@handle_errors(user_message="Note delete karne mein problem, Boss.")
async def delete_note(note_id: int = None) -> str:
    """Delete a note by ID, or delete the last note."""
    notes = _load_notes()
    if not notes:
        return "Koi notes nahi hain delete karne ke liye, Boss."

    if note_id is None:
        removed = notes.pop()
    else:
        note_id = int(note_id)
        notes = [n for n in notes if n['id'] != note_id]
        removed = {"title": f"Note #{note_id}"}

    _save_notes(notes)
    return f"Note delete kar diya: {removed.get('title', 'last note')}"


@handle_errors(user_message="Notes clear karne mein problem, Boss.")
async def clear_all_notes() -> str:
    """Delete all notes."""
    _save_notes([])
    return "Sab notes clear kar diye, Boss!"
