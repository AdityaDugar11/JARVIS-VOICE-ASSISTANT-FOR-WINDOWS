# JARVIS GOAT — Portable Edition

## Quick Start
1. Install Ollama from https://ollama.ai
2. Run: `ollama pull gemma4:31b-cloud` (or your preferred model)
3. Double-click **JARVIS.bat** to launch with UI

## Requirements
- Windows 10/11 (64-bit)
- Ollama installed and running
- Microphone for voice commands
- ~8GB RAM minimum

## First Time Setup
1. Copy `.env.example` to `.env` in the `app/` folder
2. Edit `.env` with your Telegram bot token and other settings
3. Run JARVIS!

## Folder Structure
```
JARVIS_Portable/
|-- JARVIS.bat            <-- Launch JARVIS (with console)
|-- JARVIS_Silent.vbs     <-- Launch JARVIS silently (for startup)
|-- python/               <-- Embedded Python (don't modify)
+-- app/                  <-- JARVIS application code
    ├── ui/dashboard.py   <-- Main entry point
    ├── brain/
    ├── tools/
    ├── voice/
    ├── memory/
    ├── data/
    └── ...
```

## Add to Windows Startup
1. Press Win+R, type `shell:startup`, press Enter
2. Copy `JARVIS_Silent.vbs` into that folder
3. JARVIS will auto-start when you log in!

## Troubleshooting
- **"Ollama not running"**: Start Ollama app first
- **No microphone**: Check Windows sound settings
- **Missing features**: Some features require external tools
  (Tesseract OCR, ffmpeg, etc.)