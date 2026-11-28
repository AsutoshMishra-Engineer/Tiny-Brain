@echo off
chcp 65001 >nul
title Tiny Brain AI Engine
rem Always run from the folder this script lives in, so model files are found.
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] venv not found. Create it with:  python -m venv venv  ^&^&  venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

echo ===================================================
echo  STARTING TINY BRAIN
echo ===================================================
echo 1. Launching the AI server on port 8000...
start "Tiny Brain Server" cmd /k "venv\Scripts\python.exe -m uvicorn deploy.app:app --host 127.0.0.1 --port 8000"
echo 2. Opening Tiny Brain in your web browser...
timeout /t 3 /nobreak >nul
start http://localhost:8000
echo ===================================================
echo  TINY BRAIN IS RUNNING:  http://localhost:8000
echo  API docs:               http://localhost:8000/docs
echo ===================================================
echo Press any key to ALSO start a Cloudflare tunnel for access from other devices,
echo or close this window to stay local only.
pause >nul
if not exist "cloudflared.exe" (
    echo [ERROR] cloudflared.exe not found in this folder.
    pause
    exit /b 1
)
start "Cloudflare Tunnel" cmd /k "cloudflared.exe tunnel --url http://localhost:8000"
