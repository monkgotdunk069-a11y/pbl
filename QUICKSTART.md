# Quick Start Guide

## 🚀 Fastest Way to Run

### Windows Users
**Just double-click:** `run.bat`

### Mac/Linux Users
Run in terminal:
```bash
./run.sh
```

---

## If the Easy Way Doesn't Work

### Windows Command Prompt/PowerShell
```bash
# Navigate to project folder
cd path\to\pblll

# Activate virtual environment
.venv\Scripts\activate

# Run the app
python todo_app.py
```

### Mac/Linux Terminal
```bash
# Navigate to project folder
cd path/to/pblll

# Activate virtual environment
source .venv/bin/activate

# Run the app
python todo_app.py
```

---

## ✅ Success!
When the app starts, you'll see a window titled "📝 Todo App" with input fields and task list.

---

## Troubleshooting

**Problem:** `ModuleNotFoundError: No module named 'PyQt5'`
- **Solution:** Make sure you activated the virtual environment first (use `run.bat` or `run.sh`)

**Problem:** Command not found for `activate`
- **Solution:** Make sure you're in the project directory (`pblll`) before running commands

**Problem:** `run.sh` won't execute
- **Solution:** Run `chmod +x run.sh` first to make it executable

---

## Virtual Environment Info

The app uses a Python virtual environment (`.venv`) to keep dependencies isolated. This is automatically created on first run.

To manually set it up:
```bash
python -m venv .venv          # Create venv
pip install -r requirements.txt  # Install packages
```
