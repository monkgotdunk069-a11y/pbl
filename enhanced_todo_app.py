"""
Enhanced Todo & Productivity App - Modern Notion-Style Interface
For MCA Students with Tasks, Finance, Profile, and Real-time Analytics

Features:
- Modern card-based UI with dark/light themes
- Sidebar navigation for multiple sections
- User profile management
- Finance tracking with categories
- Real-time charts and graphs
- Google Cloud sync support
- Daily progress tracking
"""

import sys
import json
from datetime import datetime, timedelta
from typing import List, Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox, QDateEdit,
    QListWidget, QListWidgetItem, QDialog, QTabWidget, QScrollArea,
    QCalendarWidget, QDoubleSpinBox, QSpinBox, QCheckBox, QMessageBox,
    QTableWidget, QTableWidgetItem, QGridLayout, QStatusBar, QSplitter,
    QRadioButton, QFrame, QSizePolicy, QInputDialog, QStackedWidget,
    QGraphicsOpacityEffect
)
from PyQt5.QtCore import Qt, QDate, QSize, pyqtSignal, QPropertyAnimation, QEasingCurve, QUrl
from PyQt5.QtGui import (
    QIcon, QPixmap, QFont, QColor, QBrush, QFont as QFontObj, QDesktopServices
)

from data_storage import DataStorage, Task, Workspace, WorkspaceStorage
from profile_manager import ProfileManager, DailyProgress
from finance_manager import FinanceManager, ExpenseCategory, IncomeSource
from charts import ChartGenerator, image_to_pixmap
from cloud_sync import LocalBackupManager, CloudSyncManager
from animated_widgets import AnimatedTaskCard, AnimatedCircularProgress
from dsa_algorithms import TaskSorter


# Modern Stylesheets
DARK_STYLESHEET = """
    QWidget {
        color: #f8fafc;
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    QMainWindow {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0f172a, stop:1 #1e293b);
    }
    QFrame#sidebar {
        background-color: rgba(15, 23, 42, 0.9);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    QFrame#kanbanColumn {
        background-color: rgba(30, 41, 59, 0.4);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
        background-color: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-radius: 10px;
        padding: 10px;
        color: #f8fafc;
    }
    QListWidget, QTableWidget {
        background-color: rgba(15, 23, 42, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        color: #f8fafc;
        gridline-color: rgba(255, 255, 255, 0.05);
    }
    QHeaderView::section {
        background-color: rgba(30, 41, 59, 0.8);
        color: #94a3b8;
        padding: 8px;
        border: none;
        font-weight: 800;
        font-size: 10px;
        text-transform: uppercase;
    }
    QPushButton {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:1 #d946ef);
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 700;
    }
    QPushButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c3aed, stop:1 #c026d3);
    }
    QDialog {
        background-color: #0f172a;
    }
    QLabel { color: #f8fafc; background: transparent; }
    QCheckBox { color: #94a3b8; }
    QScrollBar:vertical {
        border: none;
        background: transparent;
        width: 8px;
    }
    QScrollBar::handle:vertical {
        background: rgba(139, 92, 246, 0.2);
        border-radius: 4px;
    }
    QComboBox::drop-down {
        border: none;
        width: 30px;
    }
    QComboBox QAbstractItemView {
        background-color: #1e293b;
        color: #f8fafc;
        selection-background-color: #8b5cf6;
        selection-color: white;
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-radius: 8px;
        outline: none;
        padding: 5px;
    }
"""

LIGHT_STYLESHEET = DARK_STYLESHEET # Defaulting to Midnight for 'Aesthetic' request


class TaskDialog(QDialog):
    """Dialog for adding/editing tasks with Zenith Aesthetic"""
    
    def __init__(self, parent=None, task: Optional[Task] = None):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle("SYNTHESIS" if not task else "REFINEMENT")
        self.setFixedWidth(500)
        self.init_ui()
    
    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        def add_field(label, widget):
            l = QLabel(label.upper())
            l.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900; letter-spacing: 1.5px; margin-bottom: 5px;")
            main_layout.addWidget(l)
            main_layout.addWidget(widget)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Capture the intent...")
        if self.task: self.title_input.setText(self.task.title)
        add_field("Intent", self.title_input)
        
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Detailed cognitive thread...")
        self.desc_input.setMaximumHeight(100)
        if self.task: self.desc_input.setPlainText(self.task.description)
        add_field("Description", self.desc_input)
        
        row = QHBoxLayout()
        v1 = QVBoxLayout(); v2 = QVBoxLayout()
        
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["low", "medium", "high"])
        if self.task: self.priority_combo.setCurrentText(self.task.priority)
        l1 = QLabel("PRIORITY NEXUS"); l1.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900;")
        v1.addWidget(l1); v1.addWidget(self.priority_combo)
        
        self.date_edit = QDateEdit(calendarPopup=True)
        self.date_edit.setDate(QDate.fromString(self.task.due_date, "yyyy-MM-dd") if self.task and self.task.due_date else QDate.currentDate())
        l2 = QLabel("TEMPORAL CONSTRAINT"); l2.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900;")
        v2.addWidget(l2); v2.addWidget(self.date_edit)
        
        row.addLayout(v1); row.addLayout(v2)
        main_layout.addLayout(row)
        
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("Semantic tags...")
        if self.task: self.tags_input.setText(", ".join(self.task.tags))
        add_field("Tags", self.tags_input)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("SYNTHESIZE")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("ABORT")
        cancel_btn.setStyleSheet("background: rgba(255, 255, 255, 0.05); color: #94a3b8;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        main_layout.addLayout(btn_layout)

    def get_data(self) -> dict:
        return {
            "title": self.title_input.text(),
            "description": self.desc_input.toPlainText(),
            "priority": self.priority_combo.currentText(),
            "due_date": self.date_edit.date().toString("yyyy-MM-dd"),
            "tags": [t.strip() for t in self.tags_input.text().split(",") if t.strip()]
        }


class FinanceDialog(QDialog):
    """Dialog for adding finance transactions"""
    
    def __init__(self, parent=None, transaction_type: Optional[str] = "expense"):
        super().__init__(parent)
        self.transaction_type = transaction_type
        self.setWindowTitle("Add " + ("Expense" if transaction_type == "expense" else "Income"))
        self.setGeometry(100, 100, 400, 300)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Amount
        layout.addWidget(QLabel("Amount (₹):"))
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setMaximum(999999)
        layout.addWidget(self.amount_spin)
        
        # Category
        layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        if self.transaction_type == "expense":
            categories = [e.value for e in ExpenseCategory]
        else:
            categories = [e.value for e in IncomeSource]
        self.category_combo.addItems(categories)
        layout.addWidget(self.category_combo)
        
        # Description
        layout.addWidget(QLabel("Description:"))
        self.desc_input = QLineEdit()
        layout.addWidget(self.desc_input)
        
        # Date
        layout.addWidget(QLabel("Date:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        layout.addWidget(self.date_edit)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_data(self) -> dict:
        return {
            "amount": self.amount_spin.value(),
            "category": self.category_combo.currentText(),
            "description": self.desc_input.text(),
            "date": self.date_edit.date().toString("yyyy-MM-dd")
        }


class EnhancedTodoApp(QMainWindow):
    """Main application window with modern UI"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📚 MCA Productivity Hub - Tasks, Finance & Progress")
        self.setGeometry(50, 50, 1400, 800)
        self.setWindowIcon(QIcon())
        
        # Initialize managers
        self.storage = DataStorage()
        self.profile_manager = ProfileManager()
        self.finance_manager = FinanceManager()
        self.backup_manager = LocalBackupManager()
        self.workspace_storage = WorkspaceStorage()
        
        # Cloud sync (optional)
        self.cloud_manager = CloudSyncManager(enable_cloud=False)
        
        # Dark mode
        self.dark_mode = True
        self.google_connected = False
        self.oracle_connected = False
        
        # Oracle Integration
        from oracle_db import OracleDBManager
        self.oracle_manager = OracleDBManager()
        
        # UI Setup
        print("Calling init_ui...")
        self.init_ui()
        print("Calling apply_stylesheet...")
        self.apply_stylesheet()
        
        # Initial load
        print("Calling refresh_all...")
        try:
            self.refresh_all()
        except Exception as e:
            print(f"Error in refresh_all: {e}")
            import traceback
            traceback.print_exc()

    def init_ui(self):
        """Initialize modern user interface"""
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content Area
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Top Bar (Search + Profile)
        top_bar = QFrame()
        top_bar.setFixedHeight(80)
        top_bar.setStyleSheet("background: rgba(15, 23, 42, 0.4); border-bottom: 1px solid rgba(255, 255, 255, 0.05);")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(40, 0, 40, 0)
        
        search = QLineEdit()
        search.setPlaceholderText("⟡ Explore Zenith...")
        search.setFixedWidth(450)
        search.setStyleSheet("background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 12px; padding: 12px 20px; color: #f8fafc;")
        top_layout.addWidget(search)
        top_layout.addStretch()
        
        # Identity removed from top right as requested
        
        content_layout.addWidget(top_bar)
        
        # Tabs
        self.main_tabs = QStackedWidget()
        self.tasks_widget = self.create_tasks_tab()
        self.dashboard_widget = self.create_dashboard_tab()
        self.profile_widget = self.create_profile_tab()
        self.finance_widget = self.create_finance_tab()
        self.analytics_widget = self.create_analytics_tab()
        self.workspace_widget = self.create_workspace_tab()
        
        self.main_tabs.addWidget(self.tasks_widget) # 0
        self.main_tabs.addWidget(self.profile_widget) # 1
        self.main_tabs.addWidget(self.finance_widget) # 2
        self.main_tabs.addWidget(self.analytics_widget) # 3
        self.main_tabs.addWidget(self.workspace_widget) # 4
        self.main_tabs.addWidget(self.dashboard_widget) # 5
        
        content_layout.addWidget(self.main_tabs)
        main_layout.addWidget(content_area)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
        self.main_tabs.setCurrentIndex(5) # Start on Dashboard

    def create_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 30, 15, 30)
        layout.setSpacing(8)
        
        # User Section
        user_info = QVBoxLayout()
        avatar = QLabel("✨")
        avatar.setStyleSheet("font-size: 32px; padding: 10px; color: #d946ef;")
        avatar.setAlignment(Qt.AlignCenter)
        name = QLabel(self.profile_manager.user_profile.name if self.profile_manager.user_profile else "CREATOR")
        name.setStyleSheet("font-weight: 900; font-size: 12px; letter-spacing: 3px; color: #f8fafc;")
        name.setAlignment(Qt.AlignCenter)
        user_info.addWidget(avatar)
        user_info.addWidget(name)
        layout.addLayout(user_info)
        layout.addSpacing(40)
        
        nav_items = [
            ("💎 DASHBOARD", 5),
            ("🌌 MY TASKS", 0),
            ("🛸 PROFILE", 1),
            ("💫 FINANCE", 2),
            ("🔮 ANALYTICS", 3),
            ("🌐 WORKSPACE", 4),
        ]
        
        self.nav_buttons = []
        for text, idx in nav_items:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    background: transparent;
                    color: #94a3b8;
                    padding: 12px 20px;
                    border-radius: 12px;
                    font-size: 11px;
                    font-weight: 800;
                    letter-spacing: 1px;
                }
                QPushButton:hover { background: rgba(139, 92, 246, 0.1); color: #8b5cf6; }
                QPushButton:checked { 
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(139, 92, 246, 0.2), stop:1 rgba(217, 70, 239, 0.2));
                    color: #f8fafc;
                    border-left: 3px solid #8b5cf6;
                }
            """)
            btn.clicked.connect(lambda checked, i=idx: self.switch_tab(i))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        layout.addStretch()
        
        add_task_btn = QPushButton("CREATE NEW +")
        add_task_btn.setObjectName("addBtn")
        add_task_btn.clicked.connect(self.add_task)
        layout.addWidget(add_task_btn)
        
        return sidebar

    def switch_tab(self, index):
        self.main_tabs.setCurrentIndex(index)
        # Highlight logic: index 0=Tasks, 1=Profile, 2=Finance, 3=Analytics, 4=Workspace, 5=Dashboard
        # Sidebar buttons are in order: Dashboard(5), Tasks(0), Profile(1), Finance(2), Analytics(3), Workspace(4)
        sidebar_order = [5, 0, 1, 2, 3, 4]
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(sidebar_order[i] == index)

    def create_tasks_tab(self) -> QWidget:
        """Remade Zenith Station: The central productivity hub."""
        widget = QWidget()
        main_layout = QVBoxLayout(widget)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(35)
        # Header: Integrated Search & Title
        header = QVBoxLayout()
        header.setSpacing(10)
        
        title_group = QHBoxLayout()
        main_title = QLabel("Zenith Station")
        main_title.setStyleSheet("font-family: 'Constantia', serif; font-size: 42px; color: #f8fafc; letter-spacing: -0.5px;")
        title_group.addWidget(main_title)
        title_group.addStretch()
        
        # Unified Control Hub
        control_hub = QHBoxLayout()
        control_hub.setSpacing(15)
        
        def create_styled_combo(items, callback):
            cb = QComboBox()
            cb.addItems(items)
            cb.setFixedWidth(180)
            cb.currentTextChanged.connect(callback)
            return cb

        self.algo_combo = create_styled_combo(["Merge Sort", "Quick Sort", "Bubble Sort"], self.refresh_tasks)
        self.sort_combo = create_styled_combo(["Priority", "Due Date", "Alphabetical"], self.refresh_tasks)

        cb_label_style = "color: #94a3b8; font-weight: 800; font-size: 10px; letter-spacing: 1px;"
        
        l_algo = QLabel("ALGO:"); l_algo.setStyleSheet(cb_label_style)
        control_hub.addWidget(l_algo); control_hub.addWidget(self.algo_combo)
        control_hub.addSpacing(20)
        l_seq = QLabel("SEQUENCE:"); l_seq.setStyleSheet(cb_label_style)
        control_hub.addWidget(l_seq); control_hub.addWidget(self.sort_combo)
        control_hub.addStretch()
        
        header.addLayout(title_group)
        header.addLayout(control_hub)
        main_layout.addLayout(header)

        kanban_layout = QHBoxLayout()
        kanban_layout.setSpacing(30)
        self.columns = {
            "in_progress": self._create_kanban_column("IN ASCENSION", "#8b5cf6"),
            "completed": self._create_kanban_column("MASTERED", "#10b981"),
            "backlog": self._create_kanban_column("STREAMS", "#6366f1")
        }
        for col_widget in self.columns.values():
            kanban_layout.addWidget(col_widget)
        main_layout.addLayout(kanban_layout)
        return widget

    def _create_kanban_column(self, title, color) -> QWidget:
        col = QFrame()
        col.setObjectName("kanbanColumn")
        layout = QVBoxLayout(col)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(15)
        
        header = QHBoxLayout()
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {color}; font-weight: 900; font-size: 11px; letter-spacing: 2px; border-bottom: 2px solid {color}; padding-bottom: 5px;")
        
        count_lbl = QLabel("0")
        count_lbl.setStyleSheet(f"background: rgba(255,255,255,0.05); color: {color}; padding: 2px 10px; border-radius: 10px; font-weight: bold; font-size: 10px;")
        
        header.addWidget(title_lbl)
        header.addWidget(count_lbl)
        header.addStretch()
        layout.addLayout(header)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        items_layout = QVBoxLayout(scroll_content)
        items_layout.setContentsMargins(0, 0, 0, 0)
        items_layout.setSpacing(15)
        items_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        col.items_layout = items_layout
        col.count_lbl = count_lbl
        return col

    def refresh_tasks(self):
        if not hasattr(self, 'columns'): return
        for col in self.columns.values():
            while col.items_layout.count():
                item = col.items_layout.takeAt(0)
                if item and item.widget(): item.widget().deleteLater()

        all_tasks = self.storage.tasks
        sort_by = self.sort_combo.currentText()
        algo = self.algo_combo.currentText()
        
        if algo == "Merge Sort": tasks, _ = TaskSorter.merge_sort(all_tasks, sort_by)
        elif algo == "Quick Sort": tasks, _ = TaskSorter.quick_sort(all_tasks, sort_by)
        elif algo == "Bubble Sort": tasks, _ = TaskSorter.bubble_sort(all_tasks, sort_by)
        else: tasks = sorted(all_tasks, key=lambda t: TaskSorter.get_key(t, sort_by))

        counts = {"in_progress": 0, "completed": 0, "backlog": 0}
        for task in tasks:
            card = self._make_task_card(task)
            if task.completed:
                self.columns["completed"].items_layout.addWidget(card)
                counts["completed"] += 1
            else:
                # Any non-completed task goes to In Progress for better visibility
                self.columns["in_progress"].items_layout.addWidget(card)
                counts["in_progress"] += 1
                
        for key, count in counts.items(): 
            self.columns[key].count_lbl.setText(str(count))
            # Hide empty columns or just keep them? Notion keeps them.

    def _make_task_card(self, task) -> QWidget:
        card = AnimatedTaskCard()
        # Ensure card adapts to our deep midnight theme
        card.set_dark(True)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        # Glassmorphism header
        header = QHBoxLayout()
        title = QLabel(task.title)
        title.setWordWrap(True)
        # Aesthetic Title Font
        title.setStyleSheet("font-family: 'Constantia', serif; font-size: 16px; font-weight: 700; color: #f8fafc;")
        if task.completed:
            f = title.font(); f.setStrikeOut(True); title.setFont(f)
            title.setStyleSheet(title.styleSheet() + " color: #64748b;")
        header.addWidget(title, 4)
        
        # Priority Glow
        p_color = {"high": "#ef4444", "medium": "#f59e0b", "low": "#10b981"}.get(task.priority, "#94a3b8")
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {p_color}; font-size: 18px;")
        header.addWidget(dot, 0, Qt.AlignTop)
        layout.addLayout(header)

        # Meta section
        meta = QHBoxLayout()
        if task.due_date:
            d = QLabel(f"⟡ {task.due_date}")
            d.setStyleSheet("color: #8b5cf6; font-size: 11px; font-weight: 700; background: rgba(139, 92, 246, 0.1); padding: 4px 10px; border-radius: 6px;")
            meta.addWidget(d)
        
        if task.tags:
            for tag in task.tags[:2]:
                t = QLabel(tag.upper())
                t.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900; letter-spacing: 1px; border: 1px solid rgba(148, 163, 184, 0.2); padding: 3px 8px; border-radius: 5px;")
                meta.addWidget(t)
        meta.addStretch()
        layout.addLayout(meta)

        # Action Line
        footer = QHBoxLayout()
        chk = QCheckBox("COMPLETE")
        chk.setStyleSheet("QCheckBox { color: #64748b; font-size: 10px; font-weight: 900; letter-spacing: 1px; } QCheckBox::indicator { width: 14px; height: 14px; }")
        chk.setChecked(task.completed)
        chk.stateChanged.connect(lambda s, tid=task.id: self._on_task_check(tid, s == Qt.Checked))
        footer.addWidget(chk)
        
        footer.addStretch()
        
        for icon, cmd in [("✏️", self._edit_specific_task), ("🗑️", self._delete_specific_task)]:
            btn = QPushButton(icon)
            btn.setFixedSize(28, 28)
            btn.setStyleSheet("background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 8px; color: #94a3b8; font-size: 12px;")
            btn.clicked.connect(lambda _, t=task.id, c=cmd: c(t))
            footer.addWidget(btn)
            
        layout.addLayout(footer)
        card.setProperty("task_id", task.id)
        return card

    def _edit_specific_task(self, tid):
        self._selected_task_id = tid
        self.edit_task()

    def _delete_specific_task(self, tid):
        self._selected_task_id = tid
        self.delete_task()

    def _select_task(self, tid):
        self._selected_task_id = tid
        self.statusBar().showMessage(f"Selected: {tid}")

    def _on_task_check(self, tid, checked):
        self.storage.update_task(tid, completed=checked)
        self.refresh_tasks()
        self.refresh_dashboard()
        
        # Auto-sync status to Google
        if getattr(self, 'google_connected', False):
            self.sync_google_calendar(silent=True)

    def create_dashboard_tab(self) -> QWidget:
        """Create a premium glassmorphism dashboard"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(40)
        
        # Header
        header = QVBoxLayout()
        greeting = QLabel("Eventide Synthesis")
        greeting.setStyleSheet("font-family: 'Constantia', serif; font-size: 48px; color: #f8fafc;")
        motto = QLabel("Your cognitive architecture, refined.")
        motto.setStyleSheet("color: #94a3b8; font-size: 16px; letter-spacing: 1px;")
        header.addWidget(greeting)
        header.addWidget(motto)
        layout.addLayout(header)
        
        # Main Grid
        grid = QHBoxLayout()
        grid.setSpacing(30)
        
        # Left Panel: Progress Circle
        progress_card = QFrame()
        progress_card.setStyleSheet("background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 24px;")
        pc_layout = QVBoxLayout(progress_card)
        pc_layout.setContentsMargins(30, 30, 30, 30)
        
        pc_layout.addWidget(QLabel("NEURAL CAPACITY"), 0, Qt.AlignCenter)
        self.progress_ring = AnimatedCircularProgress(size=220)
        pc_layout.addWidget(self.progress_ring, 0, Qt.AlignCenter)
        
        # Mini stats inside progress card
        mini_stats = QHBoxLayout()
        def create_mini(lbl, attr):
            v = QVBoxLayout()
            l = QLabel(lbl); l.setStyleSheet("color: #94a3b8; font-size: 9px; font-weight: 900; letter-spacing: 1px;")
            val = QLabel("0"); val.setStyleSheet("font-size: 18px; font-weight: 700; color: #f8fafc;")
            setattr(self, attr, val)
            v.addWidget(l); v.addWidget(val)
            return v
        mini_stats.addLayout(create_mini("TASKS", "dash_tasks_label"))
        mini_stats.addLayout(create_mini("MASTERED", "dash_completed_label"))
        mini_stats.addLayout(create_mini("SYNC", "dash_study_label"))
        pc_layout.addLayout(mini_stats)
        
        grid.addWidget(progress_card, 2)
        
        # Right Panel: Quick Access
        quick_panel = QVBoxLayout()
        quick_panel.setSpacing(20)
        
        def create_aesthetic_card(title, value_attr, icon):
            card = QFrame()
            card.setStyleSheet("background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 16px;")
            l = QHBoxLayout(card)
            l.setContentsMargins(20, 20, 20, 20)
            
            txt = QVBoxLayout()
            t = QLabel(title); t.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900; letter-spacing: 2px;")
            v = QLabel("0"); v.setStyleSheet("font-size: 24px; font-weight: 400; color: #f8fafc; font-family: 'Constantia', serif;")
            setattr(self, value_attr, v)
            txt.addWidget(t); txt.addWidget(v)
            
            l.addLayout(txt)
            l.addStretch()
            ic = QLabel(icon); ic.setStyleSheet("font-size: 32px; color: rgba(139, 92, 246, 0.5);")
            l.addWidget(ic)
            return card

        quick_panel.addWidget(create_aesthetic_card("WEALTH INDEX", "dash_balance_label", "💎"))
        quick_panel.addWidget(create_aesthetic_card("COGNITIVE FLOW", "dash_productivity_label", "🧠"))
        quick_panel.addWidget(create_aesthetic_card("CHRONOS", "week_tasks_label", "⌛"))
        
        grid.addLayout(quick_panel, 3)
        # Google Calendar Integration Buttons
        sync_btn_layout = QHBoxLayout()
        self.dash_sync_google_btn = QPushButton("🔗 SYNC GOOGLE CHRONOS")
        self.dash_sync_google_btn.setStyleSheet("background: rgba(66, 133, 244, 0.2); color: #4285f4; border: 1px solid #4285f4; border-radius: 12px; padding: 15px; font-weight: 900;")
        self.dash_sync_google_btn.clicked.connect(self.sync_google_calendar)
        
        self.dash_open_cal_btn = QPushButton("📅 OPEN CALENDAR")
        self.dash_open_cal_btn.setStyleSheet("background: rgba(52, 168, 83, 0.2); color: #34A853; border: 1px solid #34A853; border-radius: 12px; padding: 15px; font-weight: 900;")
        self.dash_open_cal_btn.clicked.connect(self.open_google_calendar)
        self.dash_open_cal_btn.setVisible(False)
        
        sync_btn_layout.addWidget(self.dash_sync_google_btn)
        sync_btn_layout.addWidget(self.dash_open_cal_btn)
        quick_panel.addLayout(sync_btn_layout)

        layout.addLayout(grid)
        
        # Recent Streams
        streams = QVBoxLayout()
        l_streams = QLabel("RECENT STREAMS")
        l_streams.setStyleSheet("color: #94a3b8; font-weight: 900; font-size: 10px; letter-spacing: 2px;")
        streams.addWidget(l_streams)
        self.recent_tasks_list = QListWidget()
        self.recent_tasks_list.setStyleSheet("background: transparent; border: none; border-top: 1px solid rgba(255, 255, 255, 0.05);")
        streams.addWidget(self.recent_tasks_list)
        layout.addLayout(streams)
        
        layout.addStretch()
        return widget

    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            task = Task(title=data["title"], description=data["description"])
            task.priority = data["priority"]; task.due_date = data["due_date"]; task.tags = data["tags"]
            self.storage.add_task(task)
            self.refresh_tasks(); self.refresh_dashboard()
            
            # Auto-sync if connected
            if self.google_connected:
                self.sync_google_calendar(silent=True)
            
            # Oracle Sync
            if self.oracle_connected:
                self.oracle_manager.save_task(task.to_dict())
                self.statusBar().showMessage("✅ Task synced to Oracle DB")

    def delete_task(self):
        if hasattr(self, '_selected_task_id') and self._selected_task_id:
            self.storage.delete_task(self._selected_task_id)
            self._selected_task_id = None
            self.refresh_tasks(); self.refresh_dashboard()

    def create_profile_tab(self) -> QWidget:
        """Aesthetic profile with high contrast"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)
        
        header = QLabel("IDENTITY SYNTAX")
        header.setStyleSheet("font-family: 'Constantia', serif; font-size: 32px; color: #f8fafc;")
        layout.addWidget(header)
        
        # Grid for profile info
        form = QFrame()
        form.setStyleSheet("background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 20px; padding: 20px;")
        form_layout = QGridLayout(form)
        form_layout.setSpacing(15)
        
        def add_profile_field(row, lbl, widget, attr_name=None):
            l = QLabel(lbl.upper())
            l.setStyleSheet("color: #94a3b8; font-size: 10px; font-weight: 900; letter-spacing: 1px;")
            form_layout.addWidget(l, row, 0)
            form_layout.addWidget(widget, row, 1)
            if attr_name: setattr(self, attr_name, widget)

        self.profile_name = QLineEdit()
        if self.profile_manager.user_profile: self.profile_name.setText(self.profile_manager.user_profile.name)
        add_profile_field(0, "Full Name", self.profile_name)

        self.profile_email = QLineEdit()
        if self.profile_manager.user_profile: self.profile_email.setText(self.profile_manager.user_profile.email)
        add_profile_field(1, "Neural Node (Email)", self.profile_email)

        self.profile_university = QLineEdit()
        if self.profile_manager.user_profile: self.profile_university.setText(self.profile_manager.user_profile.university)
        add_profile_field(2, "Academy", self.profile_university)

        self.profile_semester = QLineEdit()
        if self.profile_manager.user_profile: self.profile_semester.setText(self.profile_manager.user_profile.semester)
        add_profile_field(3, "Current Cycle", self.profile_semester)

        self.profile_cgpa = QDoubleSpinBox()
        self.profile_cgpa.setMaximum(4.0)
        if self.profile_manager.user_profile: self.profile_cgpa.setValue(self.profile_manager.user_profile.cgpa)
        add_profile_field(4, "Efficiency Rating", self.profile_cgpa)

        layout.addWidget(form)

        # Bio
        layout.addWidget(QLabel("COGNITIVE BIOGRAPHY"))
        self.profile_bio = QTextEdit()
        self.profile_bio.setMaximumHeight(100)
        if self.profile_manager.user_profile: self.profile_bio.setText(self.profile_manager.user_profile.bio)
        layout.addWidget(self.profile_bio)
        
        # Integration
        layout.addSpacing(20)
        layout.addWidget(QLabel("TEMPORAL INTEGRATION"))
        sync_panel = QHBoxLayout()
        self.profile_connect_google_btn = QPushButton("🔗 SYNC GOOGLE CHRONOS")
        self.profile_connect_google_btn.clicked.connect(self.sync_google_calendar)
        self.profile_connect_google_btn.setStyleSheet("background: #4285f4; color: white; font-weight: 900; padding: 15px;")
        
        self.profile_open_cal_btn = QPushButton("📅 OPEN CALENDAR")
        self.profile_open_cal_btn.clicked.connect(self.open_google_calendar)
        self.profile_open_cal_btn.setStyleSheet("background: #34A853; color: white; font-weight: 900; padding: 15px;")
        self.profile_open_cal_btn.setVisible(False)
        
        sync_panel.addWidget(self.profile_connect_google_btn)
        sync_panel.addWidget(self.profile_open_cal_btn)
        
        # Oracle Connect
        self.oracle_btn = QPushButton("💾 CONNECT TO ORACLE")
        self.oracle_btn.setStyleSheet("background: #f39c12; color: white; font-weight: 900; padding: 15px;")
        self.oracle_btn.clicked.connect(self.connect_to_oracle)
        sync_panel.addWidget(self.oracle_btn)
        
        self.oracle_inspect_btn = QPushButton("🔍 INSPECT LIVE DB")
        self.oracle_inspect_btn.setStyleSheet("background: rgba(255, 255, 255, 0.05); color: #94a3b8; border: 1px solid rgba(255, 255, 255, 0.1); padding: 15px; font-weight: 700;")
        self.oracle_inspect_btn.clicked.connect(self.inspect_oracle_db)
        self.oracle_inspect_btn.setVisible(False)
        sync_panel.addWidget(self.oracle_inspect_btn)
        
        save_btn = QPushButton("💾 PERPETUATE IDENTITY")
        save_btn.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:1 #ec4899); font-weight: 900;")
        save_btn.clicked.connect(self.save_profile)
        sync_panel.addWidget(save_btn)
        
        layout.addLayout(sync_panel)
        layout.addStretch()
        return widget
    
    def create_finance_tab(self) -> QWidget:
        """Aesthetic finance hub"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)
        
        header = QLabel("CAPITAL STREAMS")
        header.setStyleSheet("font-family: 'Constantia', serif; font-size: 32px; color: #f8fafc;")
        layout.addWidget(header)
        
        # Summary Grid
        summary = QHBoxLayout()
        summary.setSpacing(20)
        
        def create_finance_card(lbl, attr, color):
            c = QFrame(); c.setStyleSheet(f"background: rgba(30, 41, 59, 0.4); border-left: 4px solid {color}; border-radius: 12px; padding: 15px;")
            l = QVBoxLayout(c)
            l.addWidget(QLabel(lbl.upper())); l.itemAt(0).widget().setStyleSheet("color: #94a3b8; font-size: 9px; font-weight: 900; letter-spacing: 1px;")
            v = QLabel("₹0"); v.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {color};")
            setattr(self, attr, v)
            l.addWidget(v); return c
            
        summary.addWidget(create_finance_card("Outflow", "today_expenses_label", "#ef4444"))
        summary.addWidget(create_finance_card("Inflow", "today_income_label", "#10b981"))
        summary.addWidget(create_finance_card("Net Worth", "balance_label", "#8b5cf6"))
        layout.addLayout(summary)
        
        # Table with glassmorphism
        self.finance_table = QTableWidget()
        self.finance_table.setColumnCount(5)
        self.finance_table.setHorizontalHeaderLabels(["DATE", "CATEGORY", "AMOUNT", "NEXUS", "THREAD"])
        self.finance_table.horizontalHeader().setStretchLastSection(True)
        self.finance_table.setShowGrid(False)
        self.finance_table.setStyleSheet("QTableWidget { background: rgba(15, 23, 42, 0.3); border: none; } QTableWidget::item { padding: 10px; }")
        layout.addWidget(self.finance_table)
        
        # Controls
        controls = QHBoxLayout()
        add_exp = QPushButton("+ RECORD OUTFLOW")
        add_exp.clicked.connect(lambda: self.add_finance("expense"))
        add_inc = QPushButton("+ RECORD INFLOW")
        add_inc.clicked.connect(lambda: self.add_finance("income"))
        add_inc.setStyleSheet("background: #10b981; color: white;")
        controls.addWidget(add_exp); controls.addWidget(add_inc)
        layout.addLayout(controls)
        
        return widget
    
    def create_analytics_tab(self) -> QWidget:
        """Aesthetic analytics projection"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)
        
        header = QLabel("COGNITIVE ANALYTICS")
        header.setStyleSheet("font-family: 'Constantia', serif; font-size: 32px; color: #f8fafc;")
        layout.addWidget(header)
        
        # Chart Display Surface
        surface = QFrame()
        surface.setStyleSheet("background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 24px;")
        s_layout = QVBoxLayout(surface)
        s_layout.setContentsMargins(20, 20, 20, 20)
        
        self.task_chart_label = QLabel()
        self.task_chart_label.setAlignment(Qt.AlignCenter)
        self.task_chart_label.setStyleSheet("background: transparent;")
        s_layout.addWidget(self.task_chart_label)
        
        layout.addWidget(surface)
        
        # Action Bar
        actions = QHBoxLayout()
        refresh_btn = QPushButton("⟳ SYNC PROJECTIONS")
        refresh_btn.clicked.connect(self.refresh_analytics)
        actions.addWidget(refresh_btn)
        actions.addStretch()
        layout.addLayout(actions)
        
        layout.addStretch()
        return widget
        


    # ─────────────────────────────────────────────────────────────────────────
    # WORKSPACE TAB  (Confluence / Google Cloud style)
    # ─────────────────────────────────────────────────────────────────────────
    def create_workspace_tab(self) -> QWidget:
        """Confluence-style workspace with spaces, pages and an editor."""
        outer = QWidget()
        outer_layout = QHBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # ── Left: Space list panel ────────────────────────────────────────────
        left_panel = QWidget()
        left_panel.setFixedWidth(220)
        left_panel.setStyleSheet("background-color: #141414; border-right: 1px solid #2a2a2a;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 12, 10, 10)
        left_layout.setSpacing(6)

        ws_title = QLabel("🌐  Spaces")
        f = QFont(); f.setBold(True); f.setPointSize(12)
        ws_title.setFont(f)
        left_layout.addWidget(ws_title)

        new_space_btn = QPushButton("＋  New Space")
        new_space_btn.clicked.connect(self.add_workspace_space)
        left_layout.addWidget(new_space_btn)
        
        left_layout.addSpacing(10)
        drive_sync_btn = QPushButton("☁️  DRIVE SYNC")
        drive_sync_btn.setStyleSheet("background-color: #4285f4; color: white; font-weight: bold; border-radius: 8px; padding: 10px;")
        drive_sync_btn.clicked.connect(self.sync_workspace_to_drive)
        left_layout.addWidget(drive_sync_btn)

        # Scrollable space cards
        spaces_scroll = QScrollArea()
        spaces_scroll.setWidgetResizable(True)
        spaces_scroll.setFrameShape(QFrame.NoFrame)
        self.spaces_list_widget = QWidget()
        self.spaces_list_layout = QVBoxLayout(self.spaces_list_widget)
        self.spaces_list_layout.setSpacing(4)
        self.spaces_list_layout.setAlignment(Qt.AlignTop)  # type: ignore
        spaces_scroll.setWidget(self.spaces_list_widget)
        left_layout.addWidget(spaces_scroll)
        outer_layout.addWidget(left_panel)

        # ── Centre: Page tree panel ───────────────────────────────────────────
        centre_panel = QWidget()
        centre_panel.setFixedWidth(200)
        centre_panel.setStyleSheet("background-color: #181818; border-right: 1px solid #2a2a2a;")
        centre_layout = QVBoxLayout(centre_panel)
        centre_layout.setContentsMargins(8, 12, 8, 8)
        centre_layout.setSpacing(6)

        self.ws_space_name_lbl = QLabel("Select a space →")
        f2 = QFont(); f2.setBold(True); f2.setPointSize(10)
        self.ws_space_name_lbl.setFont(f2)
        self.ws_space_name_lbl.setWordWrap(True)
        centre_layout.addWidget(self.ws_space_name_lbl)

        new_page_btn = QPushButton("📄  New Page")
        new_page_btn.clicked.connect(self.add_workspace_page)
        centre_layout.addWidget(new_page_btn)

        self.pages_list = QListWidget()
        self.pages_list.currentRowChanged.connect(self.on_ws_page_selected)
        centre_layout.addWidget(self.pages_list)

        del_page_btn = QPushButton("🗑  Delete Page")
        del_page_btn.clicked.connect(self.delete_workspace_page)
        centre_layout.addWidget(del_page_btn)
        outer_layout.addWidget(centre_panel)

        # ── Right: Editor panel ───────────────────────────────────────────────
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 12, 16, 12)
        right_layout.setSpacing(8)

        # Breadcrumb
        self.ws_breadcrumb = QLabel("Space  /  Page")
        self.ws_breadcrumb.setStyleSheet("color:#666; font-size:11px;")
        right_layout.addWidget(self.ws_breadcrumb)

        # Page title
        self.ws_page_title_input = QLineEdit()
        self.ws_page_title_input.setPlaceholderText("Page title…")
        tf = QFont(); tf.setPointSize(14); tf.setBold(True)
        self.ws_page_title_input.setFont(tf)
        self.ws_page_title_input.setStyleSheet(
            "border: none; border-bottom: 2px solid #5e7ce0; border-radius:0; "
            "background: transparent; padding: 4px 0;"
        )
        right_layout.addWidget(self.ws_page_title_input)

        # Editor toolbar
        toolbar = QHBoxLayout()
        save_page_btn = QPushButton("💾  Save")
        save_page_btn.clicked.connect(self.save_workspace_page)
        del_space_btn = QPushButton("🗑  Delete Space")
        del_space_btn.clicked.connect(self.delete_workspace_space)
        edit_space_btn = QPushButton("✏️  Edit Space")
        edit_space_btn.clicked.connect(self.edit_workspace_space)
        toolbar.addWidget(save_page_btn)
        toolbar.addWidget(edit_space_btn)
        toolbar.addWidget(del_space_btn)
        toolbar.addStretch()
        right_layout.addLayout(toolbar)

        # Page content editor
        self.ws_page_editor = QTextEdit()
        self.ws_page_editor.setPlaceholderText(
            "Start writing…\n\nUse plain text or Markdown-like formatting.\n"
            "## Heading  |  **bold**  |  - list item"
        )
        right_layout.addWidget(self.ws_page_editor)

        # Metadata footer
        self.ws_page_meta = QLabel("")
        self.ws_page_meta.setStyleSheet("color:#555; font-size:10px;")
        right_layout.addWidget(self.ws_page_meta)

        outer_layout.addWidget(right_panel, 1)

        # Internal state
        self._current_ws_id = None
        self._current_page_id = None

        # Populate spaces
        self.refresh_workspace_spaces()
        return outer

    def refresh_workspace_spaces(self):
        """Rebuild the space card list in the left panel."""
        if not hasattr(self, 'spaces_list_layout'):
            return
        while self.spaces_list_layout.count():
            item = self.spaces_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for ws in self.workspace_storage.workspaces:
            card = QFrame()
            card.setObjectName("wsCard")
            card.setFrameShape(QFrame.StyledPanel)
            card.setCursor(Qt.PointingHandCursor)  # type: ignore
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(10, 8, 10, 8)
            card_layout.setSpacing(2)

            # Icon + name row
            name_row = QHBoxLayout()
            icon_lbl = QLabel(ws.icon)
            icon_lbl.setStyleSheet(f"font-size:18px; color:{ws.color};")
            icon_lbl.setFixedWidth(26)
            name_lbl = QLabel(ws.name)
            nf = QFont(); nf.setBold(True); nf.setPointSize(10)
            name_lbl.setFont(nf)
            name_row.addWidget(icon_lbl)
            name_row.addWidget(name_lbl)
            name_row.addStretch()
            card_layout.addLayout(name_row)

            if ws.description:
                desc_lbl = QLabel(ws.description[:40] + ("…" if len(ws.description) > 40 else ""))
                desc_lbl.setStyleSheet("color:#888; font-size:9px;")
                card_layout.addWidget(desc_lbl)

            pages_lbl = QLabel(f"{len(ws.pages)} page{'s' if len(ws.pages) != 1 else ''}")
            pages_lbl.setStyleSheet(f"color:{ws.color}; font-size:9px; font-weight:bold;")
            card_layout.addWidget(pages_lbl)

            ws_id = ws.id
            card.mousePressEvent = lambda e, wid=ws_id: self.select_workspace_space(wid)
            self.spaces_list_layout.addWidget(card)

    def select_workspace_space(self, ws_id: str):
        """Switch to a workspace space, populating the page list."""
        self._current_ws_id = ws_id
        self._current_page_id = None
        ws = self.workspace_storage.get_workspace(ws_id)
        if not ws:
            return
        self.ws_space_name_lbl.setText(f"{ws.icon}  {ws.name}")
        self.pages_list.clear()
        for page in ws.pages:
            self.pages_list.addItem(page["title"])
        # Clear editor
        self.ws_page_title_input.clear()
        self.ws_page_editor.clear()
        self.ws_breadcrumb.setText(f"{ws.name}")
        self.ws_page_meta.setText("")

    def on_ws_page_selected(self, row: int):
        """Load the selected page into the editor."""
        if not self._current_ws_id or row < 0:
            return
        ws = self.workspace_storage.get_workspace(self._current_ws_id)
        if not ws or row >= len(ws.pages):
            return
        page = ws.pages[row]
        self._current_page_id = page["id"]
        self.ws_page_title_input.setText(page["title"])
        self.ws_page_editor.setPlainText(page["content"])
        self.ws_breadcrumb.setText(f"{ws.name}  /  {page['title']}")
        updated = page.get("updated_at", "")[:19].replace("T", " ")
        self.ws_page_meta.setText(f"Last updated: {updated}")

    def save_workspace_page(self):
        """Save the currently open page."""
        if not self._current_ws_id or not self._current_page_id:
            QMessageBox.warning(self, "Warning", "No page selected to save.")
            return
        ws = self.workspace_storage.get_workspace(self._current_ws_id)
        if ws:
            ws.update_page(
                self._current_page_id,
                title=self.ws_page_title_input.text(),
                content=self.ws_page_editor.toPlainText()
            )
            self.workspace_storage.save_workspaces()
            self.select_workspace_space(self._current_ws_id)
            self.statusBar().showMessage("💾 Page saved")
            
            # Auto-backup to Drive
            if getattr(self, 'google_connected', False):
                self.sync_workspace_to_drive(silent=True)

    def add_workspace_space(self):
        """Create a new workspace space."""
        name, ok = QInputDialog.getText(self, "New Space", "Space name:")
        if not ok or not name.strip():
            return
        desc, _ = QInputDialog.getText(self, "New Space", "Description (optional):")
        icons = ["📁","🚀","💡","🎯","🔬","📚","🛠️","🌍","💼","🎨"]
        import random
        colors = ["#5e7ce0","#e74c3c","#2ecc71","#f39c12","#9b59b6","#1abc9c","#e67e22"]
        ws = Workspace(
            name=name.strip(),
            description=desc.strip(),
            icon=random.choice(icons),
            color=random.choice(colors)
        )
        ws.add_page("Home", f"# {name.strip()}\n\nWelcome to your new space!")
        self.workspace_storage.add_workspace(ws)
        self.refresh_workspace_spaces()
        self.statusBar().showMessage(f"✅ Space '{name}' created")

    def edit_workspace_space(self):
        """Edit the current workspace space name/description/icon."""
        if not self._current_ws_id:
            QMessageBox.warning(self, "Warning", "Select a space first.")
            return
        ws = self.workspace_storage.get_workspace(self._current_ws_id)
        if not ws:
            return
        name, ok = QInputDialog.getText(self, "Edit Space", "Space name:", text=ws.name)
        if not ok:
            return
        desc, _ = QInputDialog.getText(self, "Edit Space", "Description:", text=ws.description)
        icon, _ = QInputDialog.getText(self, "Edit Space", "Icon (emoji):", text=ws.icon)
        self.workspace_storage.update_workspace(
            self._current_ws_id, name=name, description=desc, icon=icon
        )
        self.refresh_workspace_spaces()
        self.select_workspace_space(self._current_ws_id)
        self.statusBar().showMessage("✅ Space updated")

    def delete_workspace_space(self):
        """Delete the current workspace space."""
        if not self._current_ws_id:
            QMessageBox.warning(self, "Warning", "Select a space first.")
            return
        reply = QMessageBox.question(self, "Delete Space",
                                     "Delete this entire space and all its pages?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.workspace_storage.delete_workspace(self._current_ws_id)
            self._current_ws_id = None
            self._current_page_id = None
            self.pages_list.clear()
            self.ws_page_title_input.clear()
            self.ws_page_editor.clear()
            self.ws_space_name_lbl.setText("Select a space →")
            self.ws_breadcrumb.setText("")
            self.refresh_workspace_spaces()
            self.statusBar().showMessage("🗑 Space deleted")

    def add_workspace_page(self):
        """Add a new page to the current space."""
        if not self._current_ws_id:
            QMessageBox.warning(self, "Warning", "Select a space first.")
            return
        title, ok = QInputDialog.getText(self, "New Page", "Page title:")
        if not ok or not title.strip():
            return
        ws = self.workspace_storage.get_workspace(self._current_ws_id)
        if ws:
            ws.add_page(title.strip(), "")
            self.workspace_storage.save_workspaces()
            self.select_workspace_space(self._current_ws_id)
            self.statusBar().showMessage(f"📄 Page '{title}' added")

    def delete_workspace_page(self):
        """Delete the selected page from the current space."""
        if not self._current_ws_id or not self._current_page_id:
            QMessageBox.warning(self, "Warning", "Select a page first.")
            return
        ws = self.workspace_storage.get_workspace(self._current_ws_id)
        if ws:
            ws.delete_page(self._current_page_id)
            self.workspace_storage.save_workspaces()
            self._current_page_id = None
            self.select_workspace_space(self._current_ws_id)
            self.statusBar().showMessage("🗑 Page deleted")
    
    # Profile Management Methods
    def save_profile(self):
        """Save profile information"""
        self.profile_manager.update_profile(
            name=self.profile_name.text(),
            email=self.profile_email.text(),
            university=self.profile_university.text(),
            semester=self.profile_semester.text(),
            cgpa=self.profile_cgpa.value(),
            bio=self.profile_bio.toPlainText()
        )
        
        # Update today's progress (safely)
        if hasattr(self, 'today_tasks_spin'):
            self.profile_manager.update_today_progress(
                tasks_completed=self.today_tasks_spin.value(),
                study_hours=self.today_study_spin.value(),
                productivity_score=self.today_productivity_spin.value(),
                mood=self.today_mood_combo.currentText()
            )
        
        self.statusBar().showMessage("✅ Profile saved")
        QMessageBox.information(self, "Success", "Profile saved successfully!")
    
    # Analytics Methods
    def refresh_analytics(self):
        """Refresh analytics using native QPainter (Enterprise Grade)"""
        if not hasattr(self, 'task_chart_label'): return
        
        # 1. Prepare Data
        stats = self.profile_manager.calculate_weekly_stats()
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        values = [0] * 7
        
        # Fill with actual progress if available
        for p in self.profile_manager.daily_progress_list[-7:]:
            try:
                dt = datetime.fromisoformat(p.date)
                values[dt.weekday()] = p.productivity_score
            except: pass

        # 2. Draw Native Chart
        from PyQt5.QtGui import QPainter, QPen, QLinearGradient
        from PyQt5.QtCore import QRect
        
        pixmap = QPixmap(800, 400)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background Grid
        painter.setPen(QPen(QColor(255, 255, 255, 20), 1))
        for i in range(5):
            y = 350 - (i * 70)
            painter.drawLine(50, y, 750, y)
            
        # Draw Bars
        bar_width = 60
        gap = 40
        for i, val in enumerate(values):
            x = 80 + (i * (bar_width + gap))
            h = int((val / 100) * 300)
            rect = QRect(x, 350 - h, bar_width, h)
            
            # Aesthetic Gradient
            grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
            grad.setColorAt(0, QColor("#8b5cf6"))
            grad.setColorAt(1, QColor("#d946ef"))
            
            painter.setBrush(grad)
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 8, 8)
            
            # Label
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(x, 375, days[i])
            
        painter.end()
        self.task_chart_label.setPixmap(pixmap)
        self.statusBar().showMessage("📊 Analytics Projections Synchronized")
    
    # Dashboard Methods
    def refresh_dashboard(self):
        """Refresh dashboard display with Zenith labels"""
        all_tasks = self.storage.get_all_tasks()
        completed_count = sum(1 for t in all_tasks if t.completed)
        total_tasks = len(all_tasks)
        balance = self.finance_manager.get_balance()
        today_progress = self.profile_manager.get_today_progress()
        
        # Primary Zenith Labels
        if hasattr(self, 'dash_tasks_label'):
            self.dash_tasks_label.setText(str(total_tasks))
        if hasattr(self, 'dash_completed_label'):
            self.dash_completed_label.setText(str(completed_count))
        if hasattr(self, 'dash_balance_label'):
            self.dash_balance_label.setText(f"₹{balance:.0f}")
        if hasattr(self, 'dash_productivity_label'):
            self.dash_productivity_label.setText(f"{today_progress.productivity_score}%")
        if hasattr(self, 'dash_study_label'):
            self.dash_study_label.setText(f"{today_progress.study_hours:.1f}h")
        
        # Weekly & Capacity
        stats = self.profile_manager.calculate_weekly_stats()
        if hasattr(self, 'week_tasks_label'):
            self.week_tasks_label.setText(str(stats['total_tasks']))
            
        if hasattr(self, 'progress_ring'):
            self.progress_ring.set_value(completed_count, max_val=total_tasks if total_tasks > 0 else 1)

        # Recent Stream
        if hasattr(self, 'recent_tasks_list'):
            self.recent_tasks_list.clear()
            for task in all_tasks[-8:]:
                self.recent_tasks_list.addItem(f"⟡ {task.title}  ·  {task.priority.upper()}")
                
        # Auto-refresh analytics when on dashboard
        if self.main_tabs.currentIndex() == 3:
            self.refresh_analytics()

    def sync_google_calendar(self, silent=False):
        """Authenticates and syncs tasks to Google Calendar"""
        if not silent:
            self.statusBar().showMessage("📅 Initiating Google Calendar Sync...")
        
        try:
            import google.oauth2
        except ImportError:
            reply = QMessageBox.question(
                self, 
                "Missing Dependencies", 
                "The Google Calendar API libraries are not installed.\n\nWould you like the app to automatically install them now? (Requires internet)",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.statusBar().showMessage("📥 Installing Google API dependencies. Please wait...")
                QApplication.processEvents() # Force UI update
                import subprocess, sys
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "google-api-python-client", "google-auth-httplib2", "google-auth-oauthlib"])
                    QMessageBox.information(self, "Success", "Dependencies installed successfully! Please click 'Sync Calendar' again.")
                    self.statusBar().showMessage("✅ Dependencies installed!")
                except Exception as e:
                    QMessageBox.critical(self, "Install Failed", f"Failed to install automatically:\n{e}\n\nPlease run 'pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib' in your terminal.")
                    self.statusBar().showMessage("❌ Install failed")
            return

        try:
            from calendar_api import GoogleCalendarIntegration
            cal = GoogleCalendarIntegration()
            tasks = self.storage.get_pending_tasks()
            
            success, msg = cal.sync_tasks(tasks)
            if success:
                self.google_connected = True
                if not silent:
                    QMessageBox.information(self, "Google Calendar Sync", msg)
                self.statusBar().showMessage("✅ Calendar synced!")
                if hasattr(self, 'profile_connect_google_btn'):
                    self.profile_connect_google_btn.setText("✅ Synced")
                    self.profile_connect_google_btn.setStyleSheet("background-color: #34A853; color: white; font-weight: 900;")
                if hasattr(self, 'dash_sync_google_btn'):
                    self.dash_sync_google_btn.setText("✅ Synced")
                if hasattr(self, 'profile_open_cal_btn'):
                    self.profile_open_cal_btn.setVisible(True)
                if hasattr(self, 'dash_open_cal_btn'):
                    self.dash_open_cal_btn.setVisible(True)
            else:
                QMessageBox.warning(self, "Sync Failed", msg + "\n\n(Make sure 'credentials.json' is in the folder)")
                self.statusBar().showMessage("❌ Calendar sync failed")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not load Calendar API: {str(e)}")
            self.statusBar().showMessage("❌ API Error")
    
    def sync_workspace_to_drive(self, silent=False):
        """Backs up the entire workstation to Google Drive/Cloud"""
        if not silent:
            self.statusBar().showMessage("☁️ Backing up Workstation to Google Drive...")
        
        try:
            from calendar_api import GoogleCalendarIntegration
            cloud = GoogleCalendarIntegration()
            
            # Aggregate all workspace data
            data = self.workspace_storage.get_all_data()
            
            # Send to real Google Drive
            success, msg = cloud.sync_to_drive(data, "zenith_workstation_backup.json")
            
            if success:
                self.statusBar().showMessage("✅ Workstation Protected in Google Drive")
                if not silent:
                    QMessageBox.information(self, "Cloud Sync", msg)
            else:
                if not silent:
                    QMessageBox.warning(self, "Sync Failed", msg)
        except Exception as e:
            if not silent:
                QMessageBox.warning(self, "Sync Failed", f"Drive backup failed: {e}")

    def open_google_calendar(self):
        """Opens Google Calendar in the default web browser"""
        QDesktopServices.openUrl(QUrl("https://calendar.google.com"))
    
    # Utility Methods
    def apply_stylesheet(self):
        """Apply stylesheet"""
        if self.dark_mode:
            self.setStyleSheet(DARK_STYLESHEET)
        else:
            self.setStyleSheet(LIGHT_STYLESHEET)
    
    def toggle_dark_mode(self):
        """Toggle dark/light mode"""
        self.dark_mode = not self.dark_mode
        self.apply_stylesheet()
        self.statusBar().showMessage("🌓 Theme changed")
    
    def create_backup(self):
        """Create data backup and sync to cloud"""
        backup_data = {
            "tasks": [t.to_dict() for t in self.storage.tasks],
            "profile": self.profile_manager.user_profile.to_dict() if self.profile_manager.user_profile else {},
            "progress": [p.to_dict() for p in self.profile_manager.daily_progress_list],
            "finance": [t.to_dict() for t in self.finance_manager.transactions],
            "workspaces": self.workspace_storage.get_all_data(),
            "timestamp": datetime.now().isoformat()
        }
        
        backup_path = self.backup_manager.create_backup(backup_data)
        if backup_path:
            self.statusBar().showMessage("✅ Local backup created. Attempting cloud sync...")
            
            # Real-time Cloud Mirroring
            try:
                from calendar_api import GoogleCalendarIntegration
                cloud = GoogleCalendarIntegration()
                success, msg = cloud.sync_to_drive(backup_data, f"zenith_system_vault_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
                
                if success:
                    QMessageBox.information(self, "Success", f"System Protected!\n\nLocal: {backup_path}\nCloud: {msg}")
                    self.statusBar().showMessage("✅ System Fully Vaulted (Local + Cloud)")
                else:
                    QMessageBox.warning(self, "Cloud Partial Fail", f"Local backup OK, but Cloud sync failed:\n{msg}")
            except Exception as e:
                QMessageBox.information(self, "Success", f"Local backup created:\n{backup_path}\n\n(Cloud sync skipped: {e})")
    
    # Finance Management Methods
    def add_finance(self, transaction_type: str):
        """Add finance transaction"""
        dialog = FinanceDialog(self, transaction_type)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            
            if transaction_type == "expense":
                self.finance_manager.add_expense(
                    data["amount"],
                    data["category"],
                    data["description"]
                )
            else:
                self.finance_manager.add_income(
                    data["amount"],
                    data["category"],
                    data["description"]
                )
            
            self.refresh_finance()
            self.statusBar().showMessage(f"✅ {transaction_type.capitalize()} added")

            # Oracle Finance Sync
            if self.oracle_connected:
                # We need a dict of the last transaction
                last_trans = self.finance_manager.transactions[-1]
                self.oracle_manager.save_finance(last_trans.to_dict())
                self.statusBar().showMessage(f"✅ {transaction_type.capitalize()} synced to Oracle")
    
    def refresh_finance(self):
        """Refresh finance display"""
        # Update summary
        today_expenses = self.finance_manager.get_today_expenses()
        today_income = self.finance_manager.get_today_income()
        balance = self.finance_manager.get_balance()
        
        if hasattr(self, 'today_expenses_label'):
            self.today_expenses_label.setText(f"{today_expenses:.2f}")
        if hasattr(self, 'today_income_label'):
            self.today_income_label.setText(f"{today_income:.2f}")
        if hasattr(self, 'balance_label'):
            self.balance_label.setText(f"{balance:.2f}")
        
        # Update table
        if hasattr(self, 'finance_table'):
            self.finance_table.setRowCount(0)
            transactions = sorted(self.finance_manager.transactions, 
                                key=lambda t: t.date, reverse=True)[:50]
            
            for i, transaction in enumerate(transactions):
                self.finance_table.insertRow(i)
                self.finance_table.setItem(i, 0, QTableWidgetItem(transaction.date))
                self.finance_table.setItem(i, 1, QTableWidgetItem(transaction.category))
                self.finance_table.setItem(i, 2, QTableWidgetItem(f"₹{transaction.amount:.2f}"))
                
                type_item = QTableWidgetItem(transaction.transaction_type.upper())
                if transaction.transaction_type == "income":
                    type_item.setForeground(QBrush(QColor("#2ecc71")))
                else:
                    type_item.setForeground(QBrush(QColor("#e74c3c")))
                self.finance_table.setItem(i, 3, type_item)
                
                self.finance_table.setItem(i, 4, QTableWidgetItem(transaction.description))
        
        # Update monthly stats
        month_expenses = self.finance_manager.get_month_expenses()
        month_income = self.finance_manager.get_month_income()
        
        if hasattr(self, 'month_expense_label'):
            self.month_expense_label.setText(f"Expenses: ₹{month_expenses:.2f}")
        if hasattr(self, 'month_income_label'):
            self.month_income_label.setText(f"Income: ₹{month_income:.2f}")
        
        if hasattr(self, 'dash_balance_label'):
            self.dash_balance_label.setText(f"₹{balance:.2f}")

    def refresh_all(self):
        """Refresh all displays"""
        try:
            print("Refreshing tasks...")
            sys.stdout.flush()
            self.refresh_tasks()
            print("Refreshing finance...")
            sys.stdout.flush()
            self.refresh_finance()
            print("Refreshing dashboard...")
            sys.stdout.flush()
            self.refresh_dashboard()
            print("Refreshing analytics...")
            sys.stdout.flush()
            try:
                self.refresh_analytics()
            except Exception as e:
                print(f"Warning: Analytics refresh failed: {e}")
                import traceback
                traceback.print_exc()
            print("All refreshes complete")
            sys.stdout.flush()
        except Exception as e:
            print(f"Error in refresh_all: {e}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()

    def connect_to_oracle(self):
        """Handle Oracle DB connection flow with Auto-Installer"""
        try:
            import oracledb
        except ImportError:
            reply = QMessageBox.question(
                self, 
                "Oracle Driver Missing", 
                "The 'oracledb' library is not installed.\n\nWould you like the app to automatically install it now? (Targets your current environment)",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.statusBar().showMessage("📥 Installing Oracle driver. Please wait...")
                QApplication.processEvents()
                import subprocess, sys
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "oracledb"])
                    # Force reload the module so it sees the new installation
                    import importlib
                    import oracle_db
                    importlib.reload(oracle_db)
                    
                    QMessageBox.information(self, "Success", "Oracle driver installed! Please click 'Connect to Oracle' again to initialize.")
                    self.statusBar().showMessage("✅ Driver installed!")
                except Exception as e:
                    QMessageBox.critical(self, "Install Failed", f"Failed to install automatically:\n{e}")
            return

        from oracle_db import OracleDBManager
        # Refresh manager state in case it was initialized before driver install
        if not hasattr(self, 'oracle_manager') or self.oracle_manager.use_simulation:
            self.oracle_manager = OracleDBManager()
            self.oracle_manager.use_simulation = False

        self.statusBar().showMessage("🔌 Connecting to Oracle RDBMS...")
        success = self.oracle_manager.connect()
        if success:
            self.oracle_connected = True
            self.oracle_btn.setText("✅ ORACLE CONNECTED")
            self.oracle_btn.setStyleSheet("background: #10b981; color: white; font-weight: 900; padding: 15px;")
            self.oracle_inspect_btn.setVisible(True)
            QMessageBox.information(self, "Oracle Success", "Successfully connected to Oracle Database.\n\nYour data is now being live-synced to enterprise storage.")
            
            # Initial Sync (Optional: upload all existing tasks)
            for t in self.storage.tasks:
                self.oracle_manager.save_task(t.to_dict())
        else:
            QMessageBox.warning(self, "Oracle Failed", "Could not connect to Oracle server.\n\nCheck your credentials in oracle_db.py or ensure the server is running.")
            self.statusBar().showMessage("❌ Oracle Connection Failed")

    def inspect_oracle_db(self):
        """Show a dialog with raw data from Oracle tables"""
        if not self.oracle_connected: return
        
        tasks = self.oracle_manager.get_all_tasks()
        finances = self.oracle_manager.get_all_finance()
        
        msg = f"🔍 ORACLE LIVE INSPECTION\n"
        msg += f"───────────────────────\n\n"
        msg += f"📋 ZENITH_TASKS ({len(tasks)} records):\n"
        for t in tasks[:5]: # Show first 5
            status = "✅" if t['completed'] else "⏳"
            msg += f"  {status} {t['title']} [{t['priority'].upper()}]\n"
        
        msg += f"\n💰 ZENITH_FINANCE ({len(finances)} records):\n"
        for f in finances[:5]:
            msg += f"  ₹{f['amount']} - {f['category']} ({f['transaction_type']})\n"
            
        msg += f"\n... and {max(0, len(tasks)-5 + len(finances)-5)} more records."
        
        QMessageBox.information(self, "Oracle Database Inspector", msg)


def main():
    """Main entry point"""
    try:
        print("Starting application...")
        sys.stdout.flush()
        app = QApplication(sys.argv)
        print("QApplication created")
        sys.stdout.flush()
        print("Creating window...")
        sys.stdout.flush()
        window = EnhancedTodoApp()
        print("Window created successfully")
        sys.stdout.flush()
        print("Showing window...")
        sys.stdout.flush()
        window.show()
        # Ensure the window is restored, moved to a visible location, and activated
        try:
            window.showNormal()
            window.move(100, 100)
            window.raise_()
            window.activateWindow()
        except Exception:
            pass
        print("Window.show() called successfully")
        sys.stdout.flush()
        try:
            # Show a simple confirmation dialog so the user can see the app started
            QMessageBox.information(None, "Enhanced Todo", "Application started. Close this dialog if you can see the window.")
        except Exception:
            pass
        print("Starting event loop...")
        sys.stdout.flush()
        exit_code = app.exec_()
        print(f"Event loop exited with code: {exit_code}")
        sys.stdout.flush()
        sys.exit(exit_code)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.stdout.flush()


if __name__ == "__main__":
    main()
