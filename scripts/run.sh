#!/bin/bash
# Quick start script for AI Python Tutor

echo "========================================"
echo "🧠 AI-Powered Python Mentor"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if [ ! -f "venv/bin/gradio" ] && [ ! -f "venv/Scripts/gradio.exe" ]; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "📝 Copying .env.example to .env..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your GOOGLE_API_KEY"
    echo "   Get your API key from: https://makersuite.google.com/app/apikey"
    echo ""
    read -p "Press Enter after you've added your API key..."
fi

# Check if database exists
if [ ! -f "data/tutor.db" ]; then
    echo "🗄️  Initializing database..."
    python scripts/setup_db.py
fi

# Run the application
echo ""
echo "🚀 Starting AI Python Tutor..."
echo ""
python src/main.py


