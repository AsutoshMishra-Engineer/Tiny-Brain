@echo off
title Tiny Brain AI Engine
echo ===================================================
echo 🧠 STARTING TINY BRAIN LOCAL TURBO ENGINE
echo ===================================================
echo 1. Launching PyTorch AI Engine on Port 8000...
start "Tiny Brain Server" cmd /k ".\venv\Scripts\python.exe -m uvicorn deploy.app:app --host 0.0.0.0 --port 8000"

echo 2. Opening Tiny Brain in your web browser...
timeout /t 2 /nobreak >nul
start http://localhost:8000

echo ===================================================
echo  TINY BRAIN IS LIVE ON YOUR LAPTOP!
echo  URL: http://localhost:8000
echo  Speed: ~0.1 seconds per response (Instant)
echo ===================================================
echo Press any key if you ALSO want to start the Cloudflare tunnel for external access...
pause >nul
start "Cloudflare Tunnel" cmd /k ".\cloudflared.exe tunnel --url http://localhost:8000"
