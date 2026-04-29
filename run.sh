#!/bin/bash

# Python Todo App Launcher for Unix/Linux/macOS

# Activate virtual environment or create it
if [ -d ".venv/bin" ]; then
    source .venv/bin/activate
else
    echo "Creating virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

echo ""
echo "Launching Todo App..."
python todo_app.py
