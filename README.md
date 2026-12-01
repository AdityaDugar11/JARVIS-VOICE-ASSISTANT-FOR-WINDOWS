# 🤖 JARVIS GOAT — Fully Local AI Voice Assistant

> **Just A Rather Very Intelligent System** — your personal, private, AI-powered computer operator.

JARVIS GOAT is a fully local AI voice assistant for Windows that uses **Ollama** for reasoning, **Edge TTS** for human-like speech, and **Google Speech Recognition** for voice input. No cloud APIs, no API keys, no paid services.

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+** — [Download](https://www.python.org/downloads/)
2. **Ollama** — [Download](https://ollama.com/download)
3. **A microphone** (optional — text mode available)

### Installation

```bash
# 1. Install Ollama and pull a model
ollama pull llama3.1:8b

# 2. Make sure Ollama is running
ollama serve

# 3. Install Python dependencies
cd "JARVIS GOAT"
pip install -r requirements.txt

# 4. (Optional) Copy and customize config
copy .env.example .env

# 5. Run JARVIS!
python main.py
```

### PyAudio on Windows

If `pip install pyaudio` fails, install it manually:

```bash
pip install pipwin
pipwin install pyaudio
```

Or download the `.whl` from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio).

---

## 🎤 How It Works

1. **Say "Jarvis"** → wake word activates the assistant
2. **Give a command** → "Open Notepad", "What's the time?", "Tell me a joke"
3. **JARVIS thinks** → sends your command to the local Ollama LLM
4. **JARVIS speaks** → responds with natural human-like voice
5. **Memory** → all conversations are saved locally in SQLite

If no microphone is detected, JARVIS automatically switches to **text input mode**.

---

## 📁 Project Structure

```
JARVIS GOAT/
├── main.py              # Entry point — run this!
├── config.py            # Configuration (zero-config defaults)
├── brain/               # Ollama LLM intelligence
│   ├── ollama_client.py # Async Ollama HTTP client
│   ├── personality.py   # JARVIS character & system prompt
│   └── intent_parser.py # Action extraction from responses
├── voice/               # Voice interface
│   ├── tts_engine.py    # Edge TTS (Hindi + English)
│   ├── stt_engine.py    # Google Speech Recognition
│   └── wake_word.py     # "Jarvis" wake word detection
├── memory/              # Conversation persistence
│   └── database.py      # SQLite memory store
├── security/            # Safety layer
│   └── confirmation.py  # Destructive action confirmation
├── utils/               # Shared utilities
│   ├── logger.py        # Structured logging
│   └── error_handler.py # Error handling
└── tools/               # Action modules (Phase 2+)
```

---

## ⚙️ Configuration

Edit the `.env` file (or set environment variables):

| Setting | Default | Description |
|---------|---------|-------------|
| `OLLAMA_MODEL` | `llama3.1:8b` | Ollama model name |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `USER_NAME` | `Boss` | What JARVIS calls you |
| `LANGUAGE` | `hinglish` | Response language |
| `WAKE_WORD` | `jarvis` | Activation keyword |
| `TTS_VOICE_HINDI` | `hi-IN-MadhurNeural` | Hindi voice |
| `TTS_VOICE_ENGLISH` | `en-US-GuyNeural` | English voice |

---

## 🛣️ Roadmap

| Phase | Status | Features |
|-------|--------|----------|
| Phase 1 | ✅ Done | Voice + Ollama brain + memory |
| Phase 2 | 🔜 | Desktop automation (apps, volume, keyboard) |
| Phase 3 | 🔜 | File intelligence (CRUD, conversions) |
| Phase 4 | 🔜 | Screen & camera vision |
| Phase 5 | 🔜 | Telegram remote control |
| Phase 6 | 🔜 | Web & media features |
| Phase 7 | 🔜 | WhatsApp automation |
| Phase 8 | 🔜 | Advanced features (code sandbox, PPT, routines) |

---

## 🔒 Privacy

- **100% local processing** — your voice and data never leave your machine
- **Ollama runs locally** — no cloud AI APIs
- **SQLite storage** — all memory stays on your disk
- **No API keys required** — Edge TTS is free and keyless

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Ollama not running" | Run `ollama serve` in a terminal |
| "Model not found" | Run `ollama pull llama3.1:8b` |
| PyAudio install fails | Use `pipwin install pyaudio` |
| No microphone | JARVIS auto-switches to text mode |
| TTS not working | Check internet (Edge TTS needs it) |

---

## 🧩 Extending JARVIS

To add a new action:

1. Add the action type in `brain/personality.py` (system prompt)
2. Add parsing logic in `brain/intent_parser.py`
3. Create the tool implementation in `tools/`
4. Wire it up in `main.py` → `_execute_action()`

---

*Built with ❤️ — Fully local, fully private, fully yours.*
# JARVIS-VOICE-ASSISTANT-FOR-WINDOWS
# JARVIS-VOICE-ASSISTANT-FOR-WINDOWS
