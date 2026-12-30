@echo off
setlocal
cd /d "%~dp0"

echo ===================================================
echo   Local AI - Qwen3-VL-8B Abliterated (Python)
echo ===================================================

if not exist "venv\Scripts\python.exe" (
    echo [1/4] Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create venv. Make sure Python 3.10+ is installed.
        pause
        exit /b 1
    )
)

call "venv\Scripts\activate.bat"

echo [2/4] Checking dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install requirements.
    pause
    exit /b 1
)
pip install llama-cpp-python==0.3.2 --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu --only-binary=:all:
if errorlevel 1 (
    echo [ERROR] Failed to install prebuilt llama-cpp-python wheel.
    pause
    exit /b 1
)

echo [3/4] Checking / Downloading Qwen3-VL-8B-Abliterated GGUF...
python download_model.py
if errorlevel 1 (
    echo [ERROR] Model download failed.
    pause
    exit /b 1
)

echo [4/4] Starting Local AI Server at http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
uvicorn app:app --host 127.0.0.1 --port 8000

pause
