@echo off
REM Enhanced MCA Productivity Hub - Windows Launcher
REM This script launches the enhanced todo app with finance, profile, and analytics

echo.
echo ╔════════════════════════════════════════════╗
echo ║  📚 MCA PRODUCTIVITY HUB - Enhanced App    ║
echo ║     Tasks | Finance | Profile | Analytics ║
echo ╚════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo 🔧 Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if requirements are installed
pip show matplotlib >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing dependencies...
    pip install -r requirements.txt
)

REM Run the enhanced app
echo 🚀 Launching MCA Productivity Hub...
python enhanced_todo_app.py

if errorlevel 1 (
    echo ❌ Error running app
    echo 📝 Please ensure all dependencies are installed:
    echo    .venv\Scripts\activate
    echo    pip install -r requirements.txt
    pause
)
