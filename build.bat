@echo off
title MyStore - Build Script
echo ================================================
echo   MyStore - Building Windows Executable
echo ================================================
echo.

:: Step 1: Install dependencies
echo [1/3] Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

:: Step 2: Install PyInstaller
echo.
echo [2/3] Installing PyInstaller...
pip install pyinstaller
if %errorlevel% neq 0 (
    echo ERROR: Failed to install PyInstaller.
    pause
    exit /b 1
)

:: Step 3: Build the executable
echo.
echo [3/3] Building executable (this may take 3-5 minutes)...
pyinstaller mystore.spec --clean --noconfirm
if %errorlevel% neq 0 (
    echo ERROR: PyInstaller build failed. Check the output above for details.
    pause
    exit /b 1
)

echo.
echo ================================================
echo   BUILD SUCCESSFUL!
echo ================================================
echo.
echo Your app is ready at:
echo   dist\MyStore\MyStore.exe
echo.
echo To distribute: copy the entire "dist\MyStore\" folder to the target PC.
echo The target PC does NOT need Python installed.
echo.
pause
