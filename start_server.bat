@echo off
echo ===================================================
echo 🧠 STARTING TINY BRAIN LOCAL FASTAPI SERVER
echo ===================================================
call .\venv\Scripts\activate.bat
python -m uvicorn deploy.app:app --host 0.0.0.0 --port 8000 --reload
pause
