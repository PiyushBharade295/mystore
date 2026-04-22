@echo off
title MyStore - Starting...
color 0A
cls

echo ================================================
echo         MYSTORE - Auto Setup and Launch
echo ================================================
echo.

:: Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo [1/4] Python found. Setting up virtual environment...
echo.

:: Create venv if it doesn't exist
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created!
) else (
    echo Virtual environment already exists. Skipping...
)
echo.

echo [2/4] Installing dependencies (this may take a few minutes on first run)...
echo.

:: Install requirements using the venv's pip
.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
.venv\Scripts\python.exe -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [WARNING] Some packages had issues. Trying with flexible versions...
    .venv\Scripts\python.exe -m pip install django asgiref sqlparse razorpay requests google-generativeai google-api-python-client cryptography Markdown pydantic tqdm --quiet
)
echo Dependencies installed!
echo.

echo [3/4] Setting up database...
echo.
.venv\Scripts\python.exe manage.py migrate --run-syncdb
echo Database ready!
echo.

echo [4/4] Starting server...
echo.
echo ================================================
echo   Server running at: http://127.0.0.1:8000/
echo   Press CTRL+C to stop the server
echo ================================================
echo.

:: Open browser after 2 seconds
start "" timeout /t 2 >nul
start "" "http://127.0.0.1:8000/"

:: Start Django server
.venv\Scripts\python.exe manage.py runserver

echo.
echo Server stopped.
pause
