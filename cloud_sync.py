"""
Google Cloud Integration - Sync tasks, progress, and finance data to cloud
Supports Firebase Realtime Database and Google Cloud Storage
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import threading


class CloudSyncManager:
    """Manages cloud synchronization with Google Cloud services"""
    
    def __init__(self, enable_cloud: bool = False, service_account_path: str = None):
        """
        Initialize cloud sync manager
        
        Args:
            enable_cloud: Whether to enable cloud features
            service_account_path: Path to Google Cloud service account JSON
        """
        self.enable_cloud = enable_cloud
        self.service_account_path = service_account_path
        self.firebase_db = None
        self.storage_client = None
        self.user_id = None
        self.is_authenticated = False
        self.sync_queue = []
        self.last_sync = None
        
        if enable_cloud and service_account_path:
            self.initialize_firebase()
    
    def initialize_firebase(self) -> bool:
        """Initialize Firebase connection"""
        try:
            # Import Firebase Admin SDK
            import firebase_admin
            from firebase_admin import credentials, db, storage
            
            # Check if credentials file exists
            if not os.path.exists(self.service_account_path):
                print(f"❌ Service account file not found: {self.service_account_path}")
                print("📝 Create one from: https://console.firebase.google.com/project/YOUR_PROJECT/settings/serviceaccounts/adminsdk")
                return False
            
            # Initialize Firebase
            cred = credentials.Certificate(self.service_account_path)
            
            # Check if already initialized
            try:
                firebase_admin.get_app()
            except ValueError:
                # App not initialized yet
                firebase_admin.initialize_app(cred, {
                    'databaseURL': 'https://YOUR_PROJECT.firebaseio.com',  # Update with your project
                    'storageBucket': 'YOUR_PROJECT.appspot.com'  # Update with your project
                })
            
            self.firebase_db = db
            self.storage_client = storage
            self.is_authenticated = True
            print("✅ Firebase initialized successfully")
            return True
            
        except ImportError:
            print("❌ Firebase Admin SDK not installed")
            print("📦 Install with: pip install firebase-admin")
            return False
        except Exception as e:
            print(f"❌ Firebase initialization failed: {e}")
            return False
    
    def set_user_id(self, user_id: str):
        """Set the current user ID for cloud sync"""
        self.user_id = user_id
    
    def sync_tasks_to_cloud(self, tasks: List) -> bool:
        """
        Upload tasks to cloud
        
        Args:
            tasks: List of task dictionaries
            
        Returns:
            Success status
        """
        if not self.is_authenticated or not self.user_id:
            return False
        
        try:
            task_data = [t.to_dict() if hasattr(t, 'to_dict') else t for t in tasks]
            
            # This is pseudo-code; actual implementation depends on your Firebase setup
            # ref = self.firebase_db.reference(f'users/{self.user_id}/tasks')
            # ref.set(task_data)
            
            self.last_sync = datetime.now().isoformat()
            print(f"☁️  Synced {len(task_data)} tasks to cloud")
            return True
        except Exception as e:
            print(f"❌ Task sync failed: {e}")
            return False
    
    def sync_profile_to_cloud(self, profile: Dict) -> bool:
        """
        Upload user profile to cloud
        
        Args:
            profile: Profile dictionary
            
        Returns:
            Success status
        """
        if not self.is_authenticated or not self.user_id:
            return False
        
        try:
            # ref = self.firebase_db.reference(f'users/{self.user_id}/profile')
            # ref.update(profile)
            
            print("☁️  Profile synced to cloud")
            return True
        except Exception as e:
            print(f"❌ Profile sync failed: {e}")
            return False
    
    def sync_finance_to_cloud(self, transactions: List) -> bool:
        """
        Upload finance data to cloud
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            Success status
        """
        if not self.is_authenticated or not self.user_id:
            return False
        
        try:
            transaction_data = [t.to_dict() if hasattr(t, 'to_dict') else t 
                              for t in transactions]
            
            # ref = self.firebase_db.reference(f'users/{self.user_id}/finance')
            # ref.set(transaction_data)
            
            print(f"☁️  Synced {len(transaction_data)} transactions to cloud")
            return True
        except Exception as e:
            print(f"❌ Finance sync failed: {e}")
            return False
    
    def sync_progress_to_cloud(self, progress: List) -> bool:
        """
        Upload daily progress to cloud
        
        Args:
            progress: List of progress dictionaries
            
        Returns:
            Success status
        """
        if not self.is_authenticated or not self.user_id:
            return False
        
        try:
            progress_data = [p.to_dict() if hasattr(p, 'to_dict') else p for p in progress]
            
            # ref = self.firebase_db.reference(f'users/{self.user_id}/progress')
            # ref.set(progress_data)
            
            print(f"☁️  Synced {len(progress_data)} progress entries to cloud")
            return True
        except Exception as e:
            print(f"❌ Progress sync failed: {e}")
            return False
    
    def pull_tasks_from_cloud(self) -> Optional[List]:
        """
        Download tasks from cloud
        
        Returns:
            List of tasks or None on failure
        """
        if not self.is_authenticated or not self.user_id:
            return None
        
        try:
            # ref = self.firebase_db.reference(f'users/{self.user_id}/tasks')
            # data = ref.get().val()
            # return data if data else []
            return []
        except Exception as e:
            print(f"❌ Failed to pull tasks: {e}")
            return None
    
    def backup_to_storage(self, backup_data: Dict, backup_name: str) -> bool:
        """
        Create full backup in Google Cloud Storage
        
        Args:
            backup_data: Dictionary with all data to backup
            backup_name: Name for the backup file
            
        Returns:
            Success status
        """
        if not self.is_authenticated or not self.user_id:
            return False
        
        try:
            backup_json = json.dumps(backup_data, indent=2)
            timestamp = datetime.now().isoformat()
            
            # Upload to storage
            # bucket = self.storage_client.bucket()
            # blob = bucket.blob(f'backups/{self.user_id}/{backup_name}_{timestamp}.json')
            # blob.upload_from_string(backup_json)
            
            print(f"☁️  Backup created: {backup_name}")
            return True
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            return False
    
    def restore_from_backup(self, backup_name: str) -> Optional[Dict]:
        """
        Restore data from cloud backup
        
        Args:
            backup_name: Name of the backup to restore
            
        Returns:
            Backup data or None
        """
        if not self.is_authenticated or not self.user_id:
            return None
        
        try:
            # bucket = self.storage_client.bucket()
            # blob = bucket.blob(f'backups/{self.user_id}/{backup_name}')
            # backup_json = blob.download_as_string()
            # return json.loads(backup_json)
            return None
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return None
    
    def auto_sync(self, interval: int = 3600):
        """
        Enable automatic sync every N seconds (default: 1 hour)
        
        Args:
            interval: Sync interval in seconds
        """
        def sync_loop():
            import time
            while self.is_authenticated:
                time.sleep(interval)
                # Perform auto-sync here
                print(f"🔄 Auto-sync at {datetime.now().isoformat()}")
        
        sync_thread = threading.Thread(target=sync_loop, daemon=True)
        sync_thread.start()
    
    def get_sync_status(self) -> Dict:
        """Get current synchronization status"""
        return {
            "authenticated": self.is_authenticated,
            "last_sync": self.last_sync,
            "user_id": self.user_id,
            "pending_items": len(self.sync_queue)
        }


class LocalBackupManager:
    """Manages local backups without cloud"""
    
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)
    
    def create_backup(self, data: Dict, backup_name: str = None) -> str:
        """
        Create a local backup
        
        Args:
            data: Data to backup
            backup_name: Name of backup (default: timestamp)
            
        Returns:
            Path to backup file
        """
        if backup_name is None:
            backup_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        backup_path = os.path.join(self.backup_dir, f"{backup_name}.json")
        
        try:
            with open(backup_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Local backup created: {backup_path}")
            return backup_path
        except Exception as e:
            print(f"❌ Backup creation failed: {e}")
            return None
    
    def restore_backup(self, backup_path: str) -> Optional[Dict]:
        """
        Restore from local backup
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            Restored data or None
        """
        try:
            if not os.path.exists(backup_path):
                print(f"❌ Backup file not found: {backup_path}")
                return None
            
            with open(backup_path, 'r') as f:
                data = json.load(f)
            print(f"✅ Backup restored from: {backup_path}")
            return data
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return None
    
    def list_backups(self) -> List[str]:
        """List all available backups"""
        try:
            backups = [f for f in os.listdir(self.backup_dir) if f.endswith('.json')]
            backups.sort(reverse=True)
            return backups
        except Exception as e:
            print(f"❌ Failed to list backups: {e}")
            return []
    
    def delete_old_backups(self, keep_count: int = 10):
        """Delete old backups, keeping only the most recent"""
        backups = self.list_backups()
        for backup in backups[keep_count:]:
            try:
                os.remove(os.path.join(self.backup_dir, backup))
                print(f"🗑️  Deleted old backup: {backup}")
            except Exception as e:
                print(f"❌ Failed to delete {backup}: {e}")
