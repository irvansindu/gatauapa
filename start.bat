@echo off
title CapCut Account Creator Bot
echo ========================================
echo    CapCut Account Creator Bot
echo ========================================
echo.
echo Starting bot...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found!
    echo Please make sure requirements.txt is in the same folder
    pause
    exit /b 1
)

REM Install dependencies if needed
echo Installing dependencies...
pip install -r requirements.txt

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install

REM Start the bot
echo.
echo Starting CapCut Account Creator Bot...
echo Press Ctrl+C to stop the bot
echo ========================================
echo.

python telegram_bot.py

REM If bot crashes, keep window open
echo.
echo Bot stopped. Press any key to exit...
pause >nul
