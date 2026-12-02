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