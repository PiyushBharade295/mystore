@echo off
title MyStore - Starting...
color 0A

echo.
echo  ================================
echo        MyStore Fashion App
echo  ================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  ERROR: Python is not installed!
    echo  Please download from: https://www.python.org/downloads/
    echo  Make sure to tick "Add Python to PATH" during install.
    echo.
    pause
    exit /b 1
)

:: Create venv if it doesn't exist
if not exist "venv\Scripts\activate.bat" (
    echo  [1/3] Setting up for first time...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt --quiet
    python manage.py migrate --run-syncdb
    echo  Setup complete!
) else (
    call venv\Scripts\activate.bat
)

echo.
echo  [OK] Starting server...
echo  [OK] Opening browser at http://127.0.0.1:8000/
echo.
echo  Keep this window open while using the app.
echo  Close this window to stop the server.
echo.

:: Open browser after 3 seconds
start /b cmd /c "timeout /t 3 /nobreak >nul && start http://127.0.0.1:8000/"

:: Start Django
python manage.py runserver --noreload
