@echo off
setlocal
cd /d "%~dp0"

echo ===================================================
echo   Local AI - Qwen3-VL-8B Abliterated (Portable)
echo ===================================================

if not exist "venv\Scripts\python.exe" (
    echo [1/5] Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create venv. Make sure Python 3.10+ is installed.
        pause
        exit /b 1
    )
)

call "venv\Scripts\activate.bat"

echo [2/5] Checking dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install requirements.
    pause
    exit /b 1
)

echo [3/5] Checking / Downloading Qwen3-VL-8B-Abliterated GGUF + mmproj...
python download_model.py
if errorlevel 1 (
    echo [ERROR] Model download failed.
    pause
    exit /b 1
)

if not exist "bin" mkdir bin
if not exist "bin\koboldcpp.exe" (
    echo [4/5] Downloading portable KoboldCpp engine ^(no installation^)...
    curl.exe -L -o "bin\koboldcpp.exe" "https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp-oldpc.exe"
    if errorlevel 1 (
        echo [ERROR] Failed to download koboldcpp.exe.
        pause
        exit /b 1
    )
)

echo [5/5] Starting Qwen3-VL-8B Engine ^(port 5001^) and Web UI ^(port 8000^)...
start "Qwen3-VL Engine" /MIN "bin\koboldcpp.exe" --model "models\Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf" --mmproj "models\Qwen3-VL-8B-Instruct-abliterated-v2.0.mmproj-Q8_0.gguf" --port 5001 --skiplauncher --contextsize 4096 --smartcontext --batchsize 512 --usevulkan --gpulayers 20 --threads 8 --flashattention --highpriority

echo Waiting for Qwen3-VL-8B engine to finish loading...
powershell -Command "for ($i=0; $i -lt 60; $i++) { try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:5001/v1/models' -TimeoutSec 2 -UseBasicParsing; if ($r.StatusCode -eq 200) { Write-Host '[OK] Engine is ready!'; break } } catch {}; Start-Sleep -Seconds 2 }"

start "" http://127.0.0.1:8000
uvicorn app:app --host 127.0.0.1 --port 8000

pause
