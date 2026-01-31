@echo off
title CapCut Account Creator Web
echo ========================================
echo    CapCut Account Creator Web
echo ========================================
echo.
echo Starting web server...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if web_requirements.txt exists
if not exist "web_requirements.txt" (
    echo ERROR: web_requirements.txt not found!
    echo Please make sure web_requirements.txt is in the same folder
    pause
    exit /b 1
)

REM Check if templates folder exists
if not exist "templates" (
    echo ERROR: templates folder not found!
    echo Please make sure templates folder is in the same directory
    pause
    exit /b 1
)

REM Install dependencies
echo Installing web dependencies...
pip install -r web_requirements.txt

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install

REM Start the web server
echo.
echo Starting CapCut Account Creator Web Server...
echo Server will run on: http://localhost:5000
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python web_app.py

REM If server crashes, keep window open
echo.
echo Server stopped. Press any key to exit...
pause >nul
