@echo off
echo ===================================================
echo 🌐 LAUNCHING CLOUDFLARE PUBLIC TUNNEL (PORT 8000)
echo ===================================================
echo Look for the URL ending with .trycloudflare.com below!
echo ===================================================
.\cloudflared.exe tunnel --url http://localhost:8000
pause
