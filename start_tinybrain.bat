@echo off
title Tiny Brain AI Launcher
echo ===================================================
echo 🧠 STARTING TINY BRAIN AI (ONE-CLICK LAUNCHER)
echo ===================================================
echo 1. Launching PyTorch AI Engine on Port 8000...
start "Tiny Brain Server" cmd /k ".\venv\Scripts\python.exe -m uvicorn deploy.app:app --host 0.0.0.0 --port 8000"

echo 2. Waiting for server to initialize...
timeout /t 3 /nobreak >nul

echo 3. Launching Secure Cloudflare Tunnel...
start "Cloudflare Tunnel" cmd /k ".\cloudflared.exe tunnel --url http://localhost:8000"

echo ===================================================
echo  TINY BRAIN IS FULLY ONLINE!
echo ===================================================
echo Look for the https://...trycloudflare.com link in
echo the 'Cloudflare Tunnel' window!
echo ===================================================
