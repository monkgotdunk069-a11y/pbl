# 📝 Python Todo App

A modern desktop Todo application built with PyQt5, featuring task management with a clean and intuitive GUI.

## Features

✨ **Core Features:**
- ➕ Add new tasks
- ✏️ Edit existing tasks with title and description
- 🗑️ Delete tasks
- ✓ Mark tasks as complete/incomplete
- 🔍 Filter tasks (All, Pending, Completed)
- 💾 Automatic data persistence (JSON-based storage)

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory:**
```bash
cd pblll
```

2. **Create a virtual environment (optional but recommended):**
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the App

### Windows
**Easy way** - Just double-click:
```
run.bat
```

Or manually:
```bash
.venv\Scripts\activate
python todo_app.py
```

### macOS / Linux
**Easy way** - Run the script:
```bash
chmod +x run.sh
./run.sh
```

Or manually:
```bash
source .venv/bin/activate
python todo_app.py
```

The application will launch with a GUI window where you can manage your tasks.

**⚠️ Important:** Always run from the project directory where the virtual environment is located.

## Usage

### Adding a Task
1. Type your task in the input field at the bottom
2. Click "➕ Add Task" or press Enter
3. Your task will appear in the list

### Editing a Task
1. Select a task from the list
2. Click "✏️ Edit" button
3. Update the title and/or description in the dialog
4. Click "Save"

### Completing a Task
1. Select a task from the list
2. Click "✓ Toggle Complete" to mark it as done
3. Completed tasks will appear with a strikethrough

### Deleting a Task
1. Select a task from the list
2. Click "🗑️ Delete" button
3. Confirm the deletion

### Filtering Tasks
- Use the dropdown menu at the top to filter tasks:
  - **All Tasks**: Show all tasks
  - **Pending**: Show only incomplete tasks
  - **Completed**: Show only completed tasks

## Data Storage

All your tasks are automatically saved to `tasks.json` in the same directory. This file is created automatically when you add your first task.

### Manual Backup
You can back up your tasks by copying the `tasks.json` file to a safe location.

## File Structure

```
pblll/
├── todo_app.py          # Main application GUI
├── data_storage.py      # Task data model and storage logic
├── requirements.txt     # Python dependencies
└── tasks.json          # Auto-generated task database
```

## Project Architecture

- **Task Class**: Represents individual todo items with metadata
- **DataStorage Class**: Handles persistence and task management
- **TaskDialog**: Dialog for adding/editing task details
- **TodoApp**: Main PyQt5 application window and UI logic

## Future Enhancements

Potential features to add:
- ⏰ Due dates and reminders
- 📂 Task categories/projects
- 🎨 Customizable themes
- 📤 Import/Export functionality
- 🔄 Task prioritization
- 📌 Recurring tasks

## License

MIT License - Feel free to use and modify as needed.

---

Made with ❤️ in Python
