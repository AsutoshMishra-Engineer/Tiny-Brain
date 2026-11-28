@echo off
chcp 65001 >nul
title Tiny Brain Agent Shell
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] venv not found. Please setup venv first.
    pause
    exit /b 1
)

venv\Scripts\python.exe -m src.generate
pause
