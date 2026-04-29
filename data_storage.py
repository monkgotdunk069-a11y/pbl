import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class Task:
    """Represents a single todo task with advanced features."""
    
    def __init__(self, title: str, description: str = "", task_id: str = None):
        self.id = task_id or datetime.now().isoformat()
        self.title = title
        self.description = description
        self.completed = False
        self.priority = "medium"  # "low", "medium", "high"
        self.due_date = None  # ISO format: YYYY-MM-DD
        self.tags = []  # List of tag strings
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "priority": self.priority,
            "due_date": self.due_date,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def from_dict(data: Dict) -> "Task":
        """Create task from dictionary."""
        task = Task(data["title"], data.get("description", ""), data["id"])
        task.completed = data["completed"]
        task.priority = data.get("priority", "medium")
        task.due_date = data.get("due_date")
        task.tags = data.get("tags", [])
        task.created_at = data["created_at"]
        task.updated_at = data["updated_at"]
        return task


class DataStorage:
    """Handles persistent storage of tasks."""
    
    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename
        self.tasks: List[Task] = []
        self.load_tasks()
    
    def save_tasks(self):
        """Save tasks to JSON file."""
        data = [task.to_dict() for task in self.tasks]
        with open(self.filename, "w") as f:
            json.dump(data, f, indent=2)
    
    def load_tasks(self):
        """Load tasks from JSON file."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(item) for item in data]
            except (json.JSONDecodeError, KeyError):
                self.tasks = []
        else:
            self.tasks = []
    
    def add_task(self, task: Task) -> Task:
        """Add a new task."""
        self.tasks.append(task)
        self.save_tasks()
        return task
    
    def update_task(self, task_id: str, **kwargs) -> Optional[Task]:
        """Update an existing task. Accepts any task field as keyword argument.
        
        Supported fields: title, description, completed, priority, due_date, tags
        """
        for task in self.tasks:
            if task.id == task_id:
                for field, value in kwargs.items():
                    if value is not None and hasattr(task, field):
                        setattr(task, field, value)
                task.updated_at = datetime.now().isoformat()
                self.save_tasks()
                return task
        return None
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task."""
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self.save_tasks()
        return True
    
    def get_task(self, task_id: str) -> Task:
        """Get a specific task."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks sorted by priority (high→low) then by creation date (newest first).
        
        Sorting Algorithm: Multi-key Sort
        - Primary key: Priority (high=3, medium=2, low=1) - descending
        - Secondary key: Created timestamp - descending (newest first)
        - Time Complexity: O(n log n) - using Timsort (Python's default sort)
        - Space Complexity: O(n) - creates new sorted list
        """
        priority_map = {"high": 3, "medium": 2, "low": 1}
        return sorted(
            self.tasks,
            key=lambda t: (priority_map.get(t.priority, 0), t.created_at),
            reverse=True
        )
    
    def sort_by_due_date(self) -> List[Task]:
        """Sort tasks by due date (earliest first, then by priority).
        
        Sorting Algorithm: Multi-key Stable Sort
        - Primary key: Due date (earliest first, None values last)
        - Secondary key: Priority (high→low)
        - Time Complexity: O(n log n)
        - Space Complexity: O(n)
        """
        def sort_key(task):
            # None (no due date) sorts last
            due_date_val = (task.due_date or "z9999-99-99")
            priority_map = {"high": 0, "medium": 1, "low": 2}
            return (due_date_val, priority_map.get(task.priority, 1))
        
        return sorted(self.tasks, key=sort_key)
    
    def sort_by_title(self) -> List[Task]:
        """Sort tasks alphabetically by title (A-Z).
        
        Sorting Algorithm: Single-key Lexicographic Sort
        - Key: Task title (case-insensitive)
        - Time Complexity: O(n log n)
        - Space Complexity: O(n)
        """
        return sorted(self.tasks, key=lambda t: t.title.lower())
    
    def get_completed_tasks(self) -> List[Task]:
        """Get completed tasks."""
        return [t for t in self.tasks if t.completed]
    
    def get_pending_tasks(self) -> List[Task]:
        """Get pending (not completed) tasks."""
        return [t for t in self.tasks if not t.completed]


class Workspace:
    """Represents a workspace/space (like Confluence spaces or Google Cloud projects)."""
    
    def __init__(self, name: str, description: str = "", icon: str = "📁", 
                 color: str = "#5e7ce0", workspace_id: str = None):
        self.id = workspace_id or datetime.now().isoformat()
        self.name = name
        self.description = description
        self.icon = icon
        self.color = color
        self.pages: List[Dict] = []  # List of page dicts {id, title, content, created_at, updated_at}
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
    
    def add_page(self, title: str, content: str = "") -> Dict:
        """Add a new page to the workspace."""
        page = {
            "id": datetime.now().isoformat(),
            "title": title,
            "content": content,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        self.pages.append(page)
        return page
    
    def update_page(self, page_id: str, title: str = None, content: str = None) -> Optional[Dict]:
        """Update a page in the workspace."""
        for page in self.pages:
            if page["id"] == page_id:
                if title is not None:
                    page["title"] = title
                if content is not None:
                    page["content"] = content
                page["updated_at"] = datetime.now().isoformat()
                return page
        return None
    
    def delete_page(self, page_id: str) -> bool:
        """Delete a page from the workspace."""
        self.pages = [p for p in self.pages if p["id"] != page_id]
        return True
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "color": self.color,
            "pages": self.pages,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def from_dict(data: Dict) -> "Workspace":
        ws = Workspace(
            name=data["name"],
            description=data.get("description", ""),
            icon=data.get("icon", "📁"),
            color=data.get("color", "#5e7ce0"),
            workspace_id=data["id"]
        )
        ws.pages = data.get("pages", [])
        ws.created_at = data.get("created_at", datetime.now().isoformat())
        ws.updated_at = data.get("updated_at", datetime.now().isoformat())
        return ws


class WorkspaceStorage:
    """Handles persistent storage of workspaces."""
    
    def __init__(self, filename: str = "workspaces.json"):
        self.filename = filename
        self.workspaces: List[Workspace] = []
        self.load_workspaces()
    
    def save_workspaces(self):
        """Save workspaces to JSON file."""
        data = [ws.to_dict() for ws in self.workspaces]
        with open(self.filename, "w") as f:
            json.dump(data, f, indent=2)
    
    def load_workspaces(self):
        """Load workspaces from JSON file."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    data = json.load(f)
                    self.workspaces = [Workspace.from_dict(item) for item in data]
            except (json.JSONDecodeError, KeyError):
                self.workspaces = []
        else:
            self.workspaces = []
            # Create a default workspace
            default_ws = Workspace(
                name="My Workspace",
                description="Default personal workspace",
                icon="🏠",
                color="#5e7ce0"
            )
            default_ws.add_page("Welcome", "# Welcome to your Workspace!\n\nStart organizing your notes, ideas, and documents here.\n\nUse the editor to create rich content pages.")
            default_ws.add_page("Meeting Notes", "## Meeting Notes\n\n- Add your meeting notes here\n- Track action items\n- Share with teammates")
            self.workspaces.append(default_ws)
            self.save_workspaces()
    
    def add_workspace(self, workspace: Workspace) -> Workspace:
        """Add a new workspace."""
        self.workspaces.append(workspace)
        self.save_workspaces()
        return workspace
    
    def update_workspace(self, ws_id: str, **kwargs) -> Optional[Workspace]:
        """Update a workspace."""
        for ws in self.workspaces:
            if ws.id == ws_id:
                for field, value in kwargs.items():
                    if value is not None and hasattr(ws, field):
                        setattr(ws, field, value)
                ws.updated_at = datetime.now().isoformat()
                self.save_workspaces()
                return ws
        return None
    
    def delete_workspace(self, ws_id: str) -> bool:
        """Delete a workspace."""
        self.workspaces = [ws for ws in self.workspaces if ws.id != ws_id]
        self.save_workspaces()
        return True
    
    def get_workspace(self, ws_id: str) -> Optional[Workspace]:
        """Get a specific workspace."""
        for ws in self.workspaces:
            if ws.id == ws_id:
                return ws
        return None
    
    def get_all_data(self) -> Dict:
        """Get all workspace data as a dictionary for backup."""
        return {
            "workspaces": [ws.to_dict() for ws in self.workspaces],
            "timestamp": datetime.now().isoformat()
        }
