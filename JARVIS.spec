# -*- mode: python ; coding: utf-8 -*-
"""
JARVIS GOAT — PyInstaller Build Spec
Builds a standalone .exe with all dependencies bundled.
Target: Windows 10/11 x64 — no Python required on target machine.
"""

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# ── Project root ──
PROJECT_ROOT = os.path.abspath('.')

# ── Collect data files from key packages ──
mediapipe_datas = collect_data_files('mediapipe')
cv2_datas = collect_data_files('cv2')
customtkinter_datas = collect_data_files('customtkinter')

# ── Hidden imports (packages that PyInstaller can't auto-detect) ──
hidden_imports = [
    # Core
    'asyncio', 'sqlite3', 'json', 'hashlib', 'queue', 'signal',
    'ctypes', 'winreg', 'uuid', 'difflib', 'zipfile', 'tempfile',
    'email', 'email.mime', 'email.mime.text', 'email.mime.multipart',
    'smtplib', 'imaplib', 'socket', 'urllib', 'urllib.request',

    # AI / ML
    'mediapipe', 'mediapipe.python', 'mediapipe.python.solutions',
    'cv2', 'numpy', 'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont',

    # Face
    'deepface', 'deepface.detectors', 'deepface.modules',

    # Voice
    'speech_recognition', 'edge_tts', 'pygame', 'pygame.mixer',

    # UI
    'customtkinter', 'tkinter', 'tkinter.ttk', 'tkinter.filedialog',
    'pystray', 'pystray._win32',

    # Desktop control
    'pyautogui', 'keyboard', 'pynput', 'pynput.keyboard', 'pynput.mouse',
    'pyperclip', 'psutil',

    # HTTP / Server
    'httpx', 'httpx._transports', 'httpx._transports.default',
    'aiohttp', 'websockets',
    'fastapi', 'uvicorn', 'uvicorn.logging', 'uvicorn.loops',
    'uvicorn.loops.asyncio', 'uvicorn.loops.auto',
    'uvicorn.protocols', 'uvicorn.protocols.websockets',
    'uvicorn.protocols.http.auto', 'uvicorn.protocols.websockets.auto',
    'uvicorn.lifespan', 'uvicorn.lifespan.on', 'uvicorn.lifespan.off',

    # Document processing
    'pptx', 'pptx.util', 'pptx.dml.color', 'pptx.enum.text',
    'docx', 'docx2pdf',
    'openpyxl',
    'PyPDF2',
    'fitz',  # PyMuPDF
    'reportlab', 'reportlab.lib', 'reportlab.pdfgen',

    # Telegram
    'telegram', 'telegram.ext',

    # OCR
    'pytesseract',

    # Image
    'rembg',

    # Misc
    'requests', 'flask',
    'dataclasses', 'typing', 'pathlib', 'logging', 'functools',
    'collections', 'contextlib', 'traceback', 'webbrowser',
    'glob', 'shutil', 'math', 'random', 're', 'io', 'base64',
    'subprocess', 'threading', 'time', 'datetime', 'sys', 'os',

    # Ollama client
    'ollama',
    'httpcore', 'httpcore._async',
    'anyio', 'anyio._backends', 'anyio._backends._asyncio',
    'sniffio', 'certifi', 'h11',
]

# Only collect safe submodules (NOT mediapipe — it drags keras/tf/torch)
hidden_imports += collect_submodules('pystray')
hidden_imports += collect_submodules('httpx')
hidden_imports += collect_submodules('httpcore')
hidden_imports += collect_submodules('uvicorn')
hidden_imports += collect_submodules('edge_tts')

# ── Data files to bundle ──
datas = [
    # Project modules
    (os.path.join(PROJECT_ROOT, 'brain'), 'brain'),
    (os.path.join(PROJECT_ROOT, 'tools'), 'tools'),
    (os.path.join(PROJECT_ROOT, 'ui'), 'ui'),
    (os.path.join(PROJECT_ROOT, 'voice'), 'voice'),
    (os.path.join(PROJECT_ROOT, 'memory'), 'memory'),
    (os.path.join(PROJECT_ROOT, 'security'), 'security'),
    (os.path.join(PROJECT_ROOT, 'server'), 'server'),
    (os.path.join(PROJECT_ROOT, 'utils'), 'utils'),

    # Config & data
    (os.path.join(PROJECT_ROOT, 'config'), 'config'),
    (os.path.join(PROJECT_ROOT, 'config.py'), '.'),
    (os.path.join(PROJECT_ROOT, 'data'), 'data'),

    # Env file
    (os.path.join(PROJECT_ROOT, '.env.example'), '.'),
]

# Add package data files
datas += mediapipe_datas
datas += cv2_datas
datas += customtkinter_datas

# ── Analysis ──
a = Analysis(
    [os.path.join(PROJECT_ROOT, 'main.py')],
    pathex=[PROJECT_ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude dev/test/heavy packages we don't need
        'matplotlib', 'scipy', 'pandas',
        'IPython', 'jupyter', 'notebook',
        'pytest', 'unittest',
        # Keras/TF crash the build — mediapipe works without them bundled
        'keras', 'keras.wrappers',
        'tensorflow.python.eager',
        'tensorflow.lite.experimental',
        'mediapipe.model_maker',
        # Other heavy stuff that crashes
        'sympy', 'networkx',
        'torchaudio', 'torchtext',
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='JARVIS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Keep console for voice/logging output
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='icon.ico',  # Uncomment if you have an icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='JARVIS',
)
