@echo off
setlocal
cd /d "%~dp0"

echo ===================================================
echo   Local AI - Qwen3-VL-8B Abliterated (OpenCode)
echo   Headless Only - No Frontend / No Python / No Install
echo ===================================================

if not exist "models\Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf" (
    echo [ERROR] Missing main model: models\Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf
    pause
    exit /b 1
)

if not exist "bin" mkdir bin
if not exist "bin\koboldcpp.exe" (
    echo [1/2] Downloading portable koboldcpp.exe ^(no install^)...
    curl.exe -L -o "bin\koboldcpp.exe" "https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp-oldpc.exe"
    if errorlevel 1 (
        echo [ERROR] Failed to download koboldcpp.exe.
        pause
        exit /b 1
    )
)

set "MMPROJ_ARG="
if exist "models\Qwen3-VL-8B-Instruct-abliterated-v2.0.mmproj-Q8_0.gguf" (
    set "MMPROJ_ARG=--mmproj models\Qwen3-VL-8B-Instruct-abliterated-v2.0.mmproj-Q8_0.gguf"
)

echo [2/2] Starting local OpenAI-compatible model server on http://127.0.0.1:5001/v1 ...
start "Qwen3-VL OpenCode Engine" /MIN "bin\koboldcpp.exe" --model "models\Qwen3-VL-8B-Instruct-abliterated-v2.0.Q4_K_M.gguf" %MMPROJ_ARG% --port 5001 --skiplauncher --contextsize 8192 --usevulkan --gpulayers 20 --threads 8 --flashattention --highpriority

echo Waiting for model to finish loading...
powershell -NoProfile -Command "$ok=$false; for ($i=0; $i -lt 90; $i++) { try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:5001/v1/models' -TimeoutSec 2 -UseBasicParsing; if ($r.StatusCode -eq 200) { Write-Host '[OK] Model server is READY on http://127.0.0.1:5001/v1'; $ok=$true; break } } catch {}; Start-Sleep -Seconds 2 }; if (-not $ok) { Write-Host '[ERROR] Timed out waiting for port 5001.'; exit 1 }"
if errorlevel 1 (
    pause
    exit /b 1
)

echo.
echo Open a terminal and run:
echo   opencode -m local/qwen3-vl-8b-abliterated
echo.
echo Press any key to close this window ^(engine stays running in minimized window^)...
pause >nul
