#!/bin/bash

# Enhanced MCA Productivity Hub - Unix Launcher
# This script launches the enhanced todo app with finance, profile, and analytics

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║  📚 MCA PRODUCTIVITY HUB - Enhanced App    ║"
echo "║     Tasks | Finance | Profile | Analytics ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Check if requirements are installed
if ! pip show matplotlib >/dev/null 2>&1; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Run the enhanced app
echo "🚀 Launching MCA Productivity Hub..."
python enhanced_todo_app.py

if [ $? -ne 0 ]; then
    echo "❌ Error running app"
    echo "📝 Please ensure all dependencies are installed:"
    echo "   source .venv/bin/activate"
    echo "   pip install -r requirements.txt"
fi
