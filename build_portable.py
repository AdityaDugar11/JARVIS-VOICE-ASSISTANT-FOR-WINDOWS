"""
JARVIS GOAT — Portable Distribution Builder
Creates a self-contained portable folder with embedded Python + all deps.
No Python installation needed on the target machine.

Usage: python build_portable.py
Output: dist/JARVIS_Portable/ — copy this folder to any Windows PC
"""

import os
import sys
import shutil
import subprocess
import urllib.request
import zipfile
import textwrap

# ── Configuration ──
PYTHON_VERSION = "3.11.9"
PYTHON_EMBED_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(PROJECT_ROOT, "dist", "JARVIS_Portable")
PYTHON_DIR = os.path.join(DIST_DIR, "python")
APP_DIR = os.path.join(DIST_DIR, "app")

# Packages to install — mediapipe installed separately with --no-deps
REQUIREMENTS = [
    "tensorflow==2.20.0", "tf-keras==2.20.1",
    "httpx==0.27.0", "aiohttp==3.13.3", "websockets==16.0", "ollama==0.6.1",
    "opencv-python-headless==4.11.0.86", "numpy==2.4.4", "Pillow==12.2.0",
    "deepface==0.0.99",
    "SpeechRecognition==3.14.5", "edge-tts==7.2.7", "pygame==2.6.1",
    "customtkinter==5.2.2", "pystray==0.19.5",
    "pyautogui==0.9.54", "keyboard==0.13.5", "pynput==1.8.1",
    "pyperclip==1.11.0", "psutil==7.2.2",
    "fastapi==0.115.0", "uvicorn==0.30.0",
    "python-pptx==1.0.2", "python-docx==1.2.0", "docx2pdf==0.1.8",
    "openpyxl==3.1.5", "PyPDF2==3.0.1", "PyMuPDF==1.27.1",
    "reportlab==4.4.0", "pytesseract==0.3.13",
    "python-telegram-bot==13.15",
    "requests==2.31.0", "PyAudio==0.2.14",
    "easyocr==1.7.2", "rembg==2.0.65",
    "matplotlib", "sounddevice", "attrs",
]

# Packages that must be installed with --no-deps (dependency conflicts)
NO_DEPS_PACKAGES = [
    "mediapipe==0.10.14",
]

# Post-install fixups
PROTOBUF_VERSION = "6.31.1"


def print_step(msg):
    print(f"\n{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}")


def clean_dist():
    print_step("Cleaning previous build...")
    if os.path.exists(DIST_DIR):
        shutil.rmtree(DIST_DIR, ignore_errors=True)
    os.makedirs(DIST_DIR, exist_ok=True)


def download_embedded_python():
    print_step(f"Downloading Python {PYTHON_VERSION} embedded...")
    zip_path = os.path.join(DIST_DIR, "python_embed.zip")

    if not os.path.exists(zip_path):
        print(f"  Downloading from {PYTHON_EMBED_URL}")
        urllib.request.urlretrieve(PYTHON_EMBED_URL, zip_path)
        print(f"  Downloaded: {os.path.getsize(zip_path) / 1024 / 1024:.1f} MB")

    # Extract
    os.makedirs(PYTHON_DIR, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(PYTHON_DIR)
    os.remove(zip_path)

    # Enable pip: edit python311._pth to uncomment import site
    pth_file = os.path.join(PYTHON_DIR, f"python311._pth")
    if os.path.exists(pth_file):
        with open(pth_file, 'r') as f:
            content = f.read()
        content = content.replace("#import site", "import site")
        # Also add the app directory to the path
        content += "\n../app\n"
        with open(pth_file, 'w') as f:
            f.write(content)
        print("  Enabled site-packages and app path in ._pth file")


def install_pip():
    print_step("Installing pip into embedded Python...")
    get_pip = os.path.join(DIST_DIR, "get-pip.py")
    urllib.request.urlretrieve("https://bootstrap.pypa.io/get-pip.py", get_pip)

    python_exe = os.path.join(PYTHON_DIR, "python.exe")
    subprocess.run([python_exe, get_pip, "--no-warn-script-location"], check=True)
    os.remove(get_pip)
    print("  pip installed successfully")


def install_packages():
    print_step("Installing packages (this may take 15-30 minutes)...")
    python_exe = os.path.join(PYTHON_DIR, "python.exe")

    total = len(REQUIREMENTS)
    for i, pkg in enumerate(REQUIREMENTS, 1):
        print(f"  [{i}/{total}] Installing {pkg}...")
        try:
            subprocess.run(
                [python_exe, "-m", "pip", "install", pkg,
                 "--no-warn-script-location", "--quiet"],
                check=True, capture_output=True, text=True, timeout=600
            )
        except subprocess.CalledProcessError as e:
            print(f"    WARNING: Failed to install {pkg}: {e.stderr[:200]}")
        except subprocess.TimeoutExpired:
            print(f"    WARNING: Timeout installing {pkg}, skipping...")

    # Install --no-deps packages (mediapipe)
    print_step("Installing conflict-bypass packages (--no-deps)...")
    for pkg in NO_DEPS_PACKAGES:
        print(f"  Installing {pkg} (no-deps)...")
        try:
            subprocess.run(
                [python_exe, "-m", "pip", "install", pkg,
                 "--no-deps", "--no-warn-script-location", "--quiet"],
                check=True, capture_output=True, text=True, timeout=300
            )
        except subprocess.CalledProcessError as e:
            print(f"    WARNING: Failed: {e.stderr[:200]}")

    # Fix protobuf version (must match TF gencode)
    print_step(f"Fixing protobuf to v{PROTOBUF_VERSION} (TF compatibility)...")
    try:
        subprocess.run(
            [python_exe, "-m", "pip", "install", f"protobuf=={PROTOBUF_VERSION}",
             "--no-warn-script-location", "--quiet", "--force-reinstall"],
            check=True, capture_output=True, text=True, timeout=120
        )
        print(f"  protobuf {PROTOBUF_VERSION} installed")
    except subprocess.CalledProcessError as e:
        print(f"    WARNING: protobuf fix failed: {e.stderr[:200]}")

    # Copy setuptools/pkg_resources from system Python (needed by telegram-bot)
    print("  Copying setuptools/pkg_resources from system Python...")
    sys_sp = os.path.join(os.path.dirname(sys.executable), "Lib", "site-packages")
    port_sp = os.path.join(PYTHON_DIR, "Lib", "site-packages")
    for pkg_dir in ["pkg_resources", "setuptools"]:
        src = os.path.join(sys_sp, pkg_dir)
        dst = os.path.join(port_sp, pkg_dir)
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copytree(src, dst)
            print(f"    Copied {pkg_dir}")


def copy_app():
    print_step("Copying JARVIS GOAT application...")

    # Directories to copy
    dirs_to_copy = [
        'brain', 'tools', 'ui', 'voice', 'memory',
        'security', 'server', 'utils', 'config', 'data'
    ]

    # Files to copy
    files_to_copy = [
        'main.py', 'config.py', 'train_face.py',
        '.env.example',
    ]

    os.makedirs(APP_DIR, exist_ok=True)

    for d in dirs_to_copy:
        src = os.path.join(PROJECT_ROOT, d)
        dst = os.path.join(APP_DIR, d)
        if os.path.exists(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
                '__pycache__', '*.pyc', '.git'
            ))
            print(f"  Copied {d}/")

    for f in files_to_copy:
        src = os.path.join(PROJECT_ROOT, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(APP_DIR, f))
            print(f"  Copied {f}")

    # Copy .env if it exists (user's config)
    env_src = os.path.join(PROJECT_ROOT, '.env')
    if os.path.exists(env_src):
        shutil.copy2(env_src, os.path.join(APP_DIR, '.env'))
        print("  Copied .env (user config)")


def create_launcher():
    print_step("Creating launcher...")

    # Create batch launcher — launches dashboard.py (with UI)
    bat_content = textwrap.dedent(r'''
        @echo off
        title JARVIS GOAT - AI Voice Assistant
        echo.
        echo  ============================================
        echo        J A R V I S   G O A T
        echo        Portable AI Voice Assistant
        echo  ============================================
        echo.
        echo  Starting JARVIS...
        echo.

        :: Set paths
        set "ROOT=%~dp0"
        set "PYTHON=%ROOT%python\python.exe"
        set "APP=%ROOT%app"

        :: Suppress noisy warnings
        set "TF_ENABLE_ONEDNN_OPTS=0"
        set "TF_CPP_MIN_LOG_LEVEL=2"
        set "PYTHONWARNINGS=ignore"

        :: Check Python exists
        if not exist "%PYTHON%" (
            echo  ERROR: Python not found at %PYTHON%
            echo  Please ensure the portable package is complete.
            pause
            exit /b 1
        )

        :: Check Ollama is running
        curl -s http://localhost:11434/api/tags >nul 2>&1
        if errorlevel 1 (
            echo  WARNING: Ollama is not running!
            echo  Please start Ollama first: https://ollama.ai
            echo  Then press any key to continue anyway...
            pause >nul
        )

        :: Run JARVIS with dashboard UI
        cd /d "%APP%"
        "%PYTHON%" ui\dashboard.py

        if errorlevel 1 (
            echo.
            echo  JARVIS exited with an error. Check the logs above.
            pause
        )
    ''').strip()

    bat_path = os.path.join(DIST_DIR, "JARVIS.bat")
    with open(bat_path, 'w', newline='\r\n') as f:
        f.write(bat_content)
    print(f"  Created JARVIS.bat")

    # Create VBS launcher for silent startup (no console window)
    vbs_content = textwrap.dedent(r'''
        Set WshShell = CreateObject("WScript.Shell")
        WshShell.CurrentDirectory = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
        WshShell.Run "JARVIS.bat", 0, False
    ''').strip()

    vbs_path = os.path.join(DIST_DIR, "JARVIS_Silent.vbs")
    with open(vbs_path, 'w', newline='\r\n') as f:
        f.write(vbs_content)
    print(f"  Created JARVIS_Silent.vbs (for startup — runs without console window)")


def create_readme():
    readme = textwrap.dedent("""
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
    """).strip()

    with open(os.path.join(DIST_DIR, "README.md"), 'w', encoding='utf-8') as f:
        f.write(readme)
    print("  Created README.md")


def verify_build():
    print_step("Verifying build...")
    python_exe = os.path.join(PYTHON_DIR, "python.exe")

    tests = [
        ("TensorFlow", "import tensorflow; print(f'  TensorFlow {tensorflow.__version__}')"),
        ("MediaPipe", "import mediapipe as mp; print(f'  MediaPipe {mp.__version__}')"),
        ("Protobuf", "import google.protobuf; print(f'  Protobuf {google.protobuf.__version__}')"),
        ("OpenCV", "import cv2; print(f'  OpenCV {cv2.__version__}')"),
        ("Telegram", "from telegram.ext import CallbackContext; print('  Telegram OK')"),
        ("CustomTkinter", "import customtkinter; print('  CustomTkinter OK')"),
        ("Pose", "import mediapipe as mp; p=mp.solutions.pose.Pose(); p.close(); print('  Pose OK')"),
    ]

    for name, cmd in tests:
        try:
            result = subprocess.run(
                [python_exe, "-c", cmd],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(result.stdout.strip())
            else:
                print(f"  {name}: FAILED")
        except:
            print(f"  {name}: FAILED (timeout)")


def print_summary():
    # Calculate folder size
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(DIST_DIR):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)

    size_mb = total_size / 1024 / 1024
    size_gb = total_size / 1024 / 1024 / 1024

    print(f"\n{'='*60}")
    print(f"  BUILD COMPLETE!")
    print(f"{'='*60}")
    print(f"  Output: {DIST_DIR}")
    print(f"  Size:   {size_gb:.2f} GB ({size_mb:.0f} MB)")
    print(f"")
    print(f"  To use on another PC:")
    print(f"  1. Copy the entire JARVIS_Portable folder")
    print(f"  2. Install Ollama on that PC")
    print(f"  3. Double-click JARVIS.bat")
    print(f"")
    print(f"  To add to startup:")
    print(f"  1. Win+R -> shell:startup")
    print(f"  2. Copy JARVIS_Silent.vbs into that folder")
    print(f"{'='*60}")


def main():
    print(f"\n  JARVIS GOAT — Portable Distribution Builder")
    print(f"  Building from: {PROJECT_ROOT}")

    clean_dist()
    download_embedded_python()
    install_pip()
    install_packages()
    copy_app()
    create_launcher()
    create_readme()
    verify_build()
    print_summary()


if __name__ == "__main__":
    main()
