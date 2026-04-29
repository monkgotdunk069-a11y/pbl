import sys
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QTextEdit, QListWidget, QListWidgetItem,
    QDialog, QLabel, QMessageBox, QComboBox, QSpinBox, QDateEdit,
    QCheckBox, QScrollArea, QFrame, QTabWidget
)
from PyQt5.QtCore import Qt, QSize, QDate
from PyQt5.QtGui import QIcon, QFont, QColor, QPixmap
from PyQt5.QtCore import QTimer
from data_storage import DataStorage, Task


# Custom Stylesheets for Modern Notion-like Design
DARK_STYLESHEET = """
QMainWindow {
    background-color: #1a1a1a;
    color: #e0e0e0;
}

QWidget {
    background-color: #1a1a1a;
    color: #e0e0e0;
}

QLineEdit, QTextEdit, QDateEdit {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border: 1px solid #404040;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}

QLineEdit:focus, QTextEdit:focus, QDateEdit:focus {
    border: 2px solid #5e7ce0;
    background-color: #333333;
}

QPushButton {
    background-color: #5e7ce0;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 10px 16px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #4a63c9;
}

QPushButton:pressed {
    background-color: #3d4fa8;
}

QComboBox {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border: 1px solid #404040;
    border-radius: 6px;
    padding: 6px;
}

QListWidget {
    background-color: #252525;
    color: #e0e0e0;
    border: none;
    border-radius: 8px;
}

QListWidget::item {
    padding: 12px;
    margin: 4px 0px;
    border-radius: 6px;
    background-color: #2d2d2d;
}

QListWidget::item:selected {
    background-color: #5e7ce0;
    color: white;
}

QListWidget::item:hover {
    background-color: #3d3d3d;
}

QLabel {
    color: #e0e0e0;
}

QCheckBox {
    color: #e0e0e0;
    spacing: 6px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 3px;
    border: 2px solid #404040;
    background-color: #2d2d2d;
}

QCheckBox::indicator:checked {
    background-color: #5e7ce0;
    border: 2px solid #5e7ce0;
}

QTabWidget::pane {
    border: 1px solid #404040;
}

QTabBar::tab {
    background-color: #2d2d2d;
    color: #e0e0e0;
    padding: 8px 16px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #5e7ce0;
}
"""

LIGHT_STYLESHEET = """
QMainWindow {
    background-color: #ffffff;
    color: #1a1a1a;
}

QWidget {
    background-color: #ffffff;
    color: #1a1a1a;
}

QLineEdit, QTextEdit, QDateEdit {
    background-color: #f5f5f5;
    color: #1a1a1a;
    border: 1px solid #e0e0e0;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}

QLineEdit:focus, QTextEdit:focus, QDateEdit:focus {
    border: 2px solid #5e7ce0;
    background-color: #fafafa;
}

QPushButton {
    background-color: #5e7ce0;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 10px 16px;
    font-weight: bold;
    font-size: 13px;
}

QPushButton:hover {
    background-color: #4a63c9;
}

QPushButton:pressed {
    background-color: #3d4fa8;
}

QComboBox {
    background-color: #f5f5f5;
    color: #1a1a1a;
    border: 1px solid #e0e0e0;
    border-radius: 6px;
    padding: 6px;
}

QListWidget {
    background-color: #fafafa;
    color: #1a1a1a;
    border: none;
    border-radius: 8px;
}

QListWidget::item {
    padding: 12px;
    margin: 4px 0px;
    border-radius: 6px;
    background-color: #f5f5f5;
}

QListWidget::item:selected {
    background-color: #5e7ce0;
    color: white;
}

QListWidget::item:hover {
    background-color: #eeeeee;
}

QLabel {
    color: #1a1a1a;
}

QCheckBox {
    color: #1a1a1a;
}
"""


class TaskDialog(QDialog):
    """Advanced dialog for adding/editing tasks with all features."""
    
    def __init__(self, parent=None, task=None, dark_mode=False):
        super().__init__(parent)
        self.task = task
        self.dark_mode = dark_mode
        self.init_ui()
        self.setStyleSheet(DARK_STYLESHEET if dark_mode else LIGHT_STYLESHEET)
    
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Task Details" if self.task else "New Task")
        self.setGeometry(100, 100, 500, 600)
        
        layout = QVBoxLayout()
        
        # Title
        title_label = QLabel("📌 Title:")
        title_label.setFont(self._bold_font(12))
        self.title_input = QLineEdit()
        if self.task:
            self.title_input.setText(self.task.title)
        layout.addWidget(title_label)
        layout.addWidget(self.title_input)
        
        # Description
        desc_label = QLabel("📝 Description:")
        desc_label.setFont(self._bold_font(12))
        self.description_input = QTextEdit()
        self.description_input.setMinimumHeight(100)
        if self.task:
            self.description_input.setText(self.task.description)
        layout.addWidget(desc_label)
        layout.addWidget(self.description_input)
        
        # Priority
        priority_label = QLabel("⚡ Priority:")
        priority_label.setFont(self._bold_font(12))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Low", "Medium", "High"])
        if self.task:
            priority_idx = ["Low", "Medium", "High"].index(self.task.priority.capitalize())
            self.priority_combo.setCurrentIndex(priority_idx)
        layout.addWidget(priority_label)
        layout.addWidget(self.priority_combo)
        
        # Due Date
        due_date_label = QLabel("📅 Due Date:")
        due_date_label.setFont(self._bold_font(12))
        self.due_date_input = QDateEdit()
        self.due_date_input.setDate(QDate.currentDate())
        self.due_date_input.setCalendarPopup(True)
        if self.task and self.task.due_date:
            self.due_date_input.setDate(QDate.fromString(self.task.due_date, "yyyy-MM-dd"))
        layout.addWidget(due_date_label)
        layout.addWidget(self.due_date_input)
        
        # Tags
        tags_label = QLabel("🏷️ Tags (comma-separated):")
        tags_label.setFont(self._bold_font(12))
        self.tags_input = QLineEdit()
        if self.task:
            self.tags_input.setText(", ".join(self.task.tags))
        layout.addWidget(tags_label)
        layout.addWidget(self.tags_input)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("✅ Save")
        cancel_btn = QPushButton("❌ Cancel")
        
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _bold_font(self, size=11):
        font = QFont()
        font.setPointSize(size)
        font.setBold(True)
        return font
    
    def get_data(self):
        """Get task data from dialog."""
        return {
            "title": self.title_input.text(),
            "description": self.description_input.toPlainText(),
            "priority": self.priority_combo.currentText().lower(),
            "due_date": self.due_date_input.date().toString("yyyy-MM-dd"),
            "tags": [tag.strip() for tag in self.tags_input.text().split(",") if tag.strip()]
        }


class TodoApp(QMainWindow):
    """Modern Notion-like Todo Application with Advanced Features."""
    
    def __init__(self):
        super().__init__()
        self.storage = DataStorage()
        self.selected_filter = "all"
        self.sort_type = "priority"
        self.dark_mode = True
        self.init_ui()
        self.load_tasks_to_list()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("📝 Notion-Style Todo App")
        self.setGeometry(50, 50, 1000, 700)
        
        # Main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("📝 My Tasks")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        
        dark_mode_btn = QPushButton("🌙" if self.dark_mode else "☀️")
        dark_mode_btn.setMaximumWidth(50)
        dark_mode_btn.clicked.connect(self.toggle_dark_mode)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(dark_mode_btn)
        layout.addLayout(header_layout)
        
        # Controls
        controls_layout = QHBoxLayout()
        
        filter_label = QLabel("Filter:")
        filter_label.setFont(self._bold_font(11))
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All Tasks", "Pending", "Completed", "High Priority", "Overdue"])
        self.filter_combo.currentIndexChanged.connect(self.on_filter_changed)
        
        sort_label = QLabel("Sort by:")
        sort_label.setFont(self._bold_font(11))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Priority", "Due Date", "Alphabetical"])
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        
        search_label = QLabel("🔍 Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search tasks...")
        self.search_input.textChanged.connect(self.on_search)
        self.search_input.setMaximumWidth(200)
        
        controls_layout.addWidget(filter_label)
        controls_layout.addWidget(self.filter_combo, 1)
        controls_layout.addWidget(sort_label)
        controls_layout.addWidget(self.sort_combo, 1)
        controls_layout.addWidget(search_label)
        controls_layout.addWidget(self.search_input)
        layout.addLayout(controls_layout)
        
        # Task list
        self.task_list = QListWidget()
        self.task_list.itemClicked.connect(self.on_task_selected)
        layout.addWidget(self.task_list)
        
        # Input section
        input_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("✨ Add a new task...")
        self.task_input.returnPressed.connect(self.add_task)
        
        add_btn = QPushButton("➕ Add Task")
        add_btn.clicked.connect(self.add_task)
        add_btn.setMinimumWidth(120)
        
        input_layout.addWidget(self.task_input)
        input_layout.addWidget(add_btn)
        layout.addLayout(input_layout)
        
        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)
        
        edit_btn = QPushButton("✏️ Edit")
        edit_btn.clicked.connect(self.edit_task)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.clicked.connect(self.delete_task)
        
        complete_btn = QPushButton("✓ Toggle Complete")
        complete_btn.clicked.connect(self.toggle_complete)
        
        stats_btn = QPushButton("📊 Stats")
        stats_btn.clicked.connect(self.show_stats)
        
        action_layout.addWidget(edit_btn)
        action_layout.addWidget(delete_btn)
        action_layout.addWidget(complete_btn)
        action_layout.addWidget(stats_btn)
        
        layout.addLayout(action_layout)
        
        main_widget.setLayout(layout)
        
        # Store button references
        self.edit_btn = edit_btn
        self.delete_btn = delete_btn
        self.complete_btn = complete_btn
        self.update_button_states()
        
        # Apply stylesheet
        self.apply_theme()
    
    def _bold_font(self, size=11):
        font = QFont()
        font.setPointSize(size)
        font.setBold(True)
        return font
    
    def toggle_dark_mode(self):
        """Toggle between dark and light mode."""
        self.dark_mode = not self.dark_mode
        self.apply_theme()
    
    def apply_theme(self):
        """Apply current theme."""
        self.setStyleSheet(DARK_STYLESHEET if self.dark_mode else LIGHT_STYLESHEET)
    
    def add_task(self):
        """Add a new task."""
        title = self.task_input.text().strip()
        
        if not title:
            QMessageBox.warning(self, "Warning", "Please enter a task title")
            return
        
        task = Task(title)
        self.storage.add_task(task)
        self.task_input.clear()
        self.load_tasks_to_list()
    
    def edit_task(self):
        """Edit the selected task."""
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task to edit")
            return
        
        task_id = current_item.data(32)
        task = self.storage.get_task(task_id)
        
        dialog = TaskDialog(self, task, self.dark_mode)
        if dialog.exec_():
            data = dialog.get_data()
            if data["title"].strip():
                self.storage.update_task(task_id, data["title"], data["description"], None)
                # Update additional fields
                task = self.storage.get_task(task_id)
                task.priority = data["priority"]
                task.due_date = data["due_date"]
                task.tags = data["tags"]
                self.storage.save_tasks()
                self.load_tasks_to_list()
            else:
                QMessageBox.warning(self, "Warning", "Task title cannot be empty")
    
    def delete_task(self):
        """Delete the selected task."""
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task to delete")
            return
        
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     "Are you sure you want to delete this task?",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            task_id = current_item.data(32)
            self.storage.delete_task(task_id)
            self.load_tasks_to_list()
    
    def toggle_complete(self):
        """Toggle task completion status."""
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task")
            return
        
        task_id = current_item.data(32)
        task = self.storage.get_task(task_id)
        self.storage.update_task(task_id, completed=not task.completed)
        self.load_tasks_to_list()
    
    def on_task_selected(self, item):
        """Handle task selection."""
        self.update_button_states()
    
    def on_filter_changed(self):
        """Handle filter change."""
        index = self.filter_combo.currentIndex()
        filters = ["all", "pending", "completed", "high_priority", "overdue"]
        self.selected_filter = filters[index]
        self.load_tasks_to_list()
    
    def on_sort_changed(self):
        """Handle sort change."""
        index = self.sort_combo.currentIndex()
        sorts = ["priority", "due_date", "alphabetical"]
        self.sort_type = sorts[index]
        self.load_tasks_to_list()
    
    def on_search(self):
        """Handle search input."""
        self.load_tasks_to_list()
    
    def update_button_states(self):
        """Enable/disable action buttons based on selection."""
        has_selection = self.task_list.currentItem() is not None
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        self.complete_btn.setEnabled(has_selection)
    
    def get_filtered_tasks(self) -> list:
        """Get tasks based on current filter."""
        today = datetime.now().date()
        
        if self.selected_filter == "all":
            tasks = self.storage.get_all_tasks()
        elif self.selected_filter == "pending":
            tasks = self.storage.get_pending_tasks()
        elif self.selected_filter == "completed":
            tasks = self.storage.get_completed_tasks()
        elif self.selected_filter == "high_priority":
            tasks = [t for t in self.storage.get_all_tasks() if t.priority == "high" and not t.completed]
        elif self.selected_filter == "overdue":
            tasks = [t for t in self.storage.get_pending_tasks() 
                    if t.due_date and datetime.strptime(t.due_date, "%Y-%m-%d").date() < today]
        else:
            tasks = self.storage.get_all_tasks()
        
        return tasks
    
    def get_sorted_tasks(self, tasks: list) -> list:
        """Sort tasks based on current sort type.
        
        Implements three sorting algorithms with documentation:
        
        1. PRIORITY-BASED SORT (Multi-key Stable Sort)
           - Algorithm: Timsort (Python's default hybrid merge+insertion sort)
           - Primary Key: Priority (high=3, medium=2, low=1) descending
           - Secondary Key: Creation timestamp descending (newest first)
           - Time Complexity: O(n log n) average and worst case
           - Space Complexity: O(n) for temporary storage
           - Stability: Yes - tasks with same priority maintain relative order
        
        2. DUE DATE SORT (Multi-key with Null Handling)
           - Algorithm: Timsort with special None handling
           - Primary Key: Due date (earliest first), None values sort last
           - Secondary Key: Priority (high→low) as tiebreaker
           - Time Complexity: O(n log n)
           - Space Complexity: O(n)
           - Use Case: Perfect for deadline-driven workflows
        
        3. ALPHABETICAL SORT (Lexicographic Single-key)
           - Algorithm: Case-insensitive lexicographic comparison
           - Key: Task title (converted to lowercase for comparison)
           - Time Complexity: O(n log n) comparisons + O(m) per title (m=title length)
           - Space Complexity: O(n)
           - Use Case: Quick task lookup by name
        """
        if self.sort_type == "priority":
            priority_map = {"high": 3, "medium": 2, "low": 1}
            return sorted(tasks, key=lambda t: (priority_map.get(t.priority, 0), t.created_at), reverse=True)
        
        elif self.sort_type == "due_date":
            def sort_key(task):
                due_date_val = (task.due_date or "z9999-99-99")
                priority_map = {"high": 0, "medium": 1, "low": 2}
                return (due_date_val, priority_map.get(task.priority, 1))
            return sorted(tasks, key=sort_key)
        
        else:  # alphabetical
            return sorted(tasks, key=lambda t: t.title.lower())
    
    def load_tasks_to_list(self):
        """Load tasks into the list widget with filtering, sorting, and search."""
        self.task_list.clear()
        
        # Get filtered tasks
        tasks = self.get_filtered_tasks()
        
        # Sort tasks
        tasks = self.get_sorted_tasks(tasks)
        
        # Search filter
        search_term = self.search_input.text().lower()
        if search_term:
            tasks = [t for t in tasks if search_term in t.title.lower() or search_term in t.description.lower()]
        
        # Display tasks
        for task in tasks:
            display_text = self._format_task_display(task)
            item = QListWidgetItem(display_text)
            item.setData(32, task.id)
            
            # Style based on status and priority
            self._style_list_item(item, task)
            
            self.task_list.addItem(item)
        
        self.update_button_states()
    
    def _format_task_display(self, task: Task) -> str:
        """Format task for display in list."""
        status = "✓" if task.completed else "○"
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(task.priority, "")
        
        due_date_str = ""
        if task.due_date:
            today = datetime.now().date()
            due_date_obj = datetime.strptime(task.due_date, "%Y-%m-%d").date()
            if due_date_obj < today:
                due_date_str = f" ⏰ OVERDUE: {task.due_date}"
            else:
                due_date_str = f" 📅 {task.due_date}"
        
        tags_str = "".join([f" #{tag}" for tag in task.tags[:2]]) if task.tags else ""
        
        return f"{status} {priority_icon} {task.title}{due_date_str}{tags_str}"
    
    def _style_list_item(self, item, task: Task):
        """Apply styling to list item based on task properties."""
        font = item.font()
        
        if task.completed:
            font.setStrikeOut(True)
            item.setFont(font)
            item.setForeground(QColor(150, 150, 150) if self.dark_mode else QColor(180, 180, 180))
        else:
            font.setStrikeOut(False)
            item.setFont(font)
            
            if task.priority == "high":
                item.setFont(self._bold_font(11))
    
    def show_stats(self):
        """Show task statistics."""
        all_tasks = self.storage.get_all_tasks()
        completed = len([t for t in all_tasks if t.completed])
        pending = len([t for t in all_tasks if not t.completed])
        high_priority = len([t for t in all_tasks if t.priority == "high" and not t.completed])
        
        stats_msg = f"""
        📊 Task Statistics
        
        Total Tasks: {len(all_tasks)}
        ✓ Completed: {completed}
        ○ Pending: {pending}
        
        Priority Breakdown:
        🔴 High Priority: {len([t for t in all_tasks if t.priority == 'high'])}
        🟡 Medium Priority: {len([t for t in all_tasks if t.priority == 'medium'])}
        🟢 Low Priority: {len([t for t in all_tasks if t.priority == 'low'])}
        
        ⏰ Overdue Tasks: {len([t for t in all_tasks if t.due_date and not t.completed and datetime.strptime(t.due_date, '%Y-%m-%d').date() < datetime.now().date()])}
        """
        
        QMessageBox.information(self, "Statistics", stats_msg)


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    window = TodoApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
