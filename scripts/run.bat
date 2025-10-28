@echo off
REM Quick start script for AI Python Tutor (Windows)

echo ========================================
echo 🧠 AI-Powered Python Mentor
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
if not exist "venv\Scripts\gradio.exe" (
    echo 📥 Installing dependencies...
    pip install -r requirements.txt
)

REM Check if .env exists
if not exist ".env" (
    echo ⚠️  Warning: .env file not found!
    echo 📝 Copying .env.example to .env...
    copy .env.example .env
    echo.
    echo ⚠️  IMPORTANT: Please edit .env and add your GOOGLE_API_KEY
    echo    Get your API key from: https://makersuite.google.com/app/apikey
    echo.
    pause
)

REM Check if database exists
if not exist "data\tutor.db" (
    echo 🗄️  Initializing database...
    python scripts\setup_db.py
)

REM Run the application
echo.
echo 🚀 Starting AI Python Tutor...
echo.
python src\main.py


