"""
Profile Manager - Handles user profile and daily progress
Stores user information and daily progress metrics
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import uuid


class UserProfile:
    """Represents a user profile with MCA student information"""
    
    def __init__(self, user_id: str = None, name: str = "", email: str = "", 
                 university: str = "", semester: str = "", cgpa: float = 0.0):
        self.user_id = user_id or str(uuid.uuid4())
        self.name = name
        self.email = email
        self.university = university
        self.semester = semester
        self.cgpa = cgpa
        self.created_at = datetime.now().isoformat()
        self.profile_picture = None
        self.bio = ""
        self.phone = ""
        
    def to_dict(self) -> Dict:
        """Convert profile to dictionary"""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "university": self.university,
            "semester": self.semester,
            "cgpa": self.cgpa,
            "created_at": self.created_at,
            "profile_picture": self.profile_picture,
            "bio": self.bio,
            "phone": self.phone
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'UserProfile':
        """Create profile from dictionary"""
        profile = UserProfile(
            user_id=data.get("user_id"),
            name=data.get("name", ""),
            email=data.get("email", ""),
            university=data.get("university", ""),
            semester=data.get("semester", ""),
            cgpa=data.get("cgpa", 0.0)
        )
        profile.profile_picture = data.get("profile_picture")
        profile.bio = data.get("bio", "")
        profile.phone = data.get("phone", "")
        profile.created_at = data.get("created_at", datetime.now().isoformat())
        return profile


class DailyProgress:
    """Tracks daily progress metrics"""
    
    def __init__(self, date: str = None):
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.tasks_completed = 0
        self.tasks_total = 0
        self.study_hours = 0.0
        self.productivity_score = 0
        self.mood = "neutral"  # neutral, happy, stressed, tired
        self.notes = ""
        self.finances_tracked = False
        self.expenses_today = 0.0
        self.income_today = 0.0
        
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "date": self.date,
            "tasks_completed": self.tasks_completed,
            "tasks_total": self.tasks_total,
            "study_hours": self.study_hours,
            "productivity_score": self.productivity_score,
            "mood": self.mood,
            "notes": self.notes,
            "finances_tracked": self.finances_tracked,
            "expenses_today": self.expenses_today,
            "income_today": self.income_today
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'DailyProgress':
        """Create from dictionary"""
        progress = DailyProgress(data.get("date"))
        progress.tasks_completed = data.get("tasks_completed", 0)
        progress.tasks_total = data.get("tasks_total", 0)
        progress.study_hours = data.get("study_hours", 0.0)
        progress.productivity_score = data.get("productivity_score", 0)
        progress.mood = data.get("mood", "neutral")
        progress.notes = data.get("notes", "")
        progress.finances_tracked = data.get("finances_tracked", False)
        progress.expenses_today = data.get("expenses_today", 0.0)
        progress.income_today = data.get("income_today", 0.0)
        return progress


class ProfileManager:
    """Manages user profile and daily progress storage"""
    
    def __init__(self, profile_file: str = "user_profile.json", 
                 progress_file: str = "daily_progress.json"):
        self.profile_file = profile_file
        self.progress_file = progress_file
        self.user_profile = None
        self.daily_progress_list: List[DailyProgress] = []
        self.load_profile()
        self.load_progress()
    
    def load_profile(self):
        """Load user profile from file"""
        try:
            if os.path.exists(self.profile_file):
                with open(self.profile_file, 'r') as f:
                    data = json.load(f)
                    self.user_profile = UserProfile.from_dict(data)
            else:
                # Create default profile
                self.user_profile = UserProfile(name="MCA Student")
                self.save_profile()
        except Exception as e:
            print(f"Error loading profile: {e}")
            self.user_profile = UserProfile(name="MCA Student")
    
    def save_profile(self):
        """Save user profile to file"""
        try:
            with open(self.profile_file, 'w') as f:
                json.dump(self.user_profile.to_dict(), f, indent=2)
        except Exception as e:
            print(f"Error saving profile: {e}")
    
    def update_profile(self, **kwargs):
        """Update profile fields"""
        if self.user_profile:
            for key, value in kwargs.items():
                if hasattr(self.user_profile, key):
                    setattr(self.user_profile, key, value)
            self.save_profile()
    
    def load_progress(self):
        """Load daily progress history"""
        try:
            if os.path.exists(self.progress_file):
                with open(self.progress_file, 'r') as f:
                    data = json.load(f)
                    self.daily_progress_list = [
                        DailyProgress.from_dict(item) for item in data
                    ]
            else:
                self.daily_progress_list = []
        except Exception as e:
            print(f"Error loading progress: {e}")
            self.daily_progress_list = []
    
    def save_progress(self):
        """Save progress to file"""
        try:
            data = [p.to_dict() for p in self.daily_progress_list]
            with open(self.progress_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving progress: {e}")
    
    def get_today_progress(self) -> DailyProgress:
        """Get or create today's progress entry"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Check if today's progress already exists
        for progress in self.daily_progress_list:
            if progress.date == today:
                return progress
        
        # Create new progress entry
        new_progress = DailyProgress(today)
        self.daily_progress_list.append(new_progress)
        self.save_progress()
        return new_progress
    
    def update_today_progress(self, **kwargs):
        """Update today's progress"""
        progress = self.get_today_progress()
        for key, value in kwargs.items():
            if hasattr(progress, key):
                setattr(progress, key, value)
        self.save_progress()
    
    def get_week_progress(self) -> List[DailyProgress]:
        """Get last 7 days of progress"""
        from datetime import timedelta
        today = datetime.now()
        week_ago = (today - timedelta(days=7)).strftime("%Y-%m-%d")
        
        return [p for p in self.daily_progress_list if p.date >= week_ago]
    
    def get_month_progress(self) -> List[DailyProgress]:
        """Get last 30 days of progress"""
        from datetime import timedelta
        today = datetime.now()
        month_ago = (today - timedelta(days=30)).strftime("%Y-%m-%d")
        
        return [p for p in self.daily_progress_list if p.date >= month_ago]
    
    def calculate_weekly_stats(self) -> Dict:
        """Calculate statistics for the week"""
        week_progress = self.get_week_progress()
        
        if not week_progress:
            return {
                "avg_productivity": 0,
                "total_tasks": 0,
                "avg_study_hours": 0,
                "total_expenses": 0,
                "total_income": 0
            }
        
        return {
            "avg_productivity": sum(p.productivity_score for p in week_progress) / len(week_progress),
            "total_tasks": sum(p.tasks_completed for p in week_progress),
            "avg_study_hours": sum(p.study_hours for p in week_progress) / len(week_progress),
            "total_expenses": sum(p.expenses_today for p in week_progress),
            "total_income": sum(p.income_today for p in week_progress)
        }
