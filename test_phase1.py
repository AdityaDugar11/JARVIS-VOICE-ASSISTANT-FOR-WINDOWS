"""Minimal verification - no emojis, no logger output."""
import sys, os, logging
os.environ["PYTHONIOENCODING"] = "utf-8"
logging.disable(logging.CRITICAL)  # Suppress all logger output
sys.path.insert(0, ".")

results = []

def check(name, cond):
    results.append((name, cond))
    print(f"  {'OK' if cond else 'FAIL'}: {name}")

print("JARVIS GOAT Phase 1 Verification")
print("-" * 40)

# Config
from config import Config
c = Config()
check("Config loads", c is not None)
check("Ollama model", c.ollama_model == "gpt-oss:120b-cloud")
check("User name", c.user_name == "Boss")
check("Wake word", c.wake_word == "jarvis")

# Error handler
from utils.error_handler import OllamaError, get_friendly_message
check("Error handler", "Ollama" in get_friendly_message(OllamaError("x")))

# Brain
from brain.ollama_client import OllamaClient
from brain.personality import build_system_prompt
from brain.intent_parser import parse_llm_response, is_destructive

check("System prompt", len(build_system_prompt("Boss", "Hinglish")) > 100)

r1 = parse_llm_response("Hello Boss")
check("Conv parse", r1.action == "conversation")

r2 = parse_llm_response('{"action": "open_app", "params": {"app_name": "notepad"}, "response": "ok"}')
check("Action parse", r2.action == "open_app")
check("Action params", r2.params.get("app_name") == "notepad")

r3 = parse_llm_response('{"action": "system", "params": {"command": "shutdown"}, "response": "bye"}')
check("Destructive", is_destructive(r3) == True)

# Voice
from voice.tts_engine import TTSEngine
from voice.stt_engine import STTEngine
from voice.wake_word import WakeWordDetector
check("TTS import", TTSEngine is not None)
check("STT import", STTEngine is not None)
check("Wake import", WakeWordDetector is not None)

# Memory
from memory.database import MemoryDB
from pathlib import Path
db = MemoryDB(Path("data/_test.db"))
db.initialize()
db.save_message("user", "hi")
db.save_message("assistant", "hello")
msgs = db.get_recent_messages(5)
check("Memory save", len(msgs) == 2)
check("Memory content", msgs[0]["role"] == "user")
db.close()
os.remove("data/_test.db")

# Security
from security.confirmation import needs_confirmation, parse_confirmation
check("Confirm shutdown", needs_confirmation("system", {"command": "shutdown"}))
check("Confirm delete", needs_confirmation("file", {"operation": "delete"}))
check("No confirm conv", not needs_confirmation("conversation"))
check("Parse yes", parse_confirmation("haan") == True)
check("Parse no", parse_confirmation("nahi") == False)

# Main
from main import JarvisAssistant
j = JarvisAssistant()
check("Main class", j is not None)

# Summary
print("-" * 40)
p = sum(1 for _, c in results if c)
f = sum(1 for _, c in results if not c)
print(f"Passed: {p}, Failed: {f}")
if f == 0:
    print("ALL TESTS PASSED")
sys.exit(0 if f == 0 else 1)
