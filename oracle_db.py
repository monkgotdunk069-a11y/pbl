"""
Oracle Database Integration for Zenith Productivity Hub
Supports Real-time Persistence, Financial Precision, and Hierarchical Workspaces
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Optional

try:
    import oracledb
    ORACLE_AVAILABLE = True
except ImportError:
    oracledb = None
    ORACLE_AVAILABLE = False

class OracleDBManager:
    """Manages connection and operations for Oracle Database"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {
            "user": "SYSTEM",
            "password": "010820",
            "dsn": "localhost:1521/xe"
        }
        self.connection = None
        self.is_connected = False
        self.use_simulation = not ORACLE_AVAILABLE
        
    def connect(self) -> bool:
        """Establish connection to Oracle DB"""
        global oracledb
        if oracledb is None:
            try:
                import oracledb
            except ImportError:
                print("❌ Oracle Connection Failed: Driver still missing.")
                return False

        if self.use_simulation:
            print("🔬 Oracle Simulation Mode: No drivers found.")
            return False
            
        try:
            # Try primary DSN (xe)
            self.connection = oracledb.connect(
                user=self.config["user"],
                password=self.config["password"],
                dsn=self.config["dsn"]
            )
            self.is_connected = True
            self.initialize_schema()
            return True
        except Exception as e:
            # Fallback for 21c XE pluggable DB
            if "XEPDB1" not in self.config["dsn"]:
                print(f"⚠️ Primary connect failed, trying fallback XEPDB1... ({e})")
                try:
                    self.connection = oracledb.connect(
                        user=self.config["user"],
                        password=self.config["password"],
                        dsn=self.config["dsn"].replace("/xe", "/XEPDB1")
                    )
                    self.is_connected = True
                    self.initialize_schema()
                    return True
                except: pass
            
            print(f"❌ Oracle Connection Failed: {e}")
            self.is_connected = False
            return False

    def initialize_schema(self):
        """Create necessary tables if they don't exist"""
        if not self.is_connected: return
        
        cursor = self.connection.cursor()
        try:
            # Table: Tasks
            cursor.execute("""
                BEGIN
                    EXECUTE IMMEDIATE 'CREATE TABLE ZENITH_TASKS (
                        id VARCHAR2(100) PRIMARY KEY,
                        title VARCHAR2(255) NOT NULL,
                        description CLOB,
                        completed NUMBER(1) DEFAULT 0,
                        priority VARCHAR2(20),
                        due_date VARCHAR2(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP
                    )';
                EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
                END;
            """)
            
            # Table: Workspaces
            cursor.execute("""
                BEGIN
                    EXECUTE IMMEDIATE 'CREATE TABLE ZENITH_WORKSPACES (
                        id VARCHAR2(100) PRIMARY KEY,
                        name VARCHAR2(100) NOT NULL,
                        description VARCHAR2(500),
                        icon VARCHAR2(20),
                        color VARCHAR2(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )';
                EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
                END;
            """)
            
            # Table: Finance
            cursor.execute("""
                BEGIN
                    EXECUTE IMMEDIATE 'CREATE TABLE ZENITH_FINANCE (
                        id VARCHAR2(100) PRIMARY KEY,
                        amount NUMBER(15, 2) NOT NULL,
                        category VARCHAR2(50),
                        description VARCHAR2(255),
                        trans_type VARCHAR2(20),
                        trans_date VARCHAR2(20)
                    )';
                EXCEPTION WHEN OTHERS THEN IF SQLCODE != -955 THEN RAISE; END IF;
                END;
            """)
            
            self.connection.commit()
            print("✅ Oracle Schema Initialized")
        except Exception as e:
            print(f"❌ Schema Initialization Failed: {e}")
        finally:
            cursor.close()

    def save_task(self, task_dict: Dict):
        """Save or Update a task in Oracle"""
        if not self.is_connected: return
        
        cursor = self.connection.cursor()
        try:
            # Merge (Upsert) logic for Oracle
            cursor.execute("""
                MERGE INTO ZENITH_TASKS t
                USING (SELECT :tid as id, :t_title as title, :t_desc as description, :t_comp as completed, 
                              :t_prio as priority, :t_due as due_date FROM dual) s
                ON (t.id = s.id)
                WHEN MATCHED THEN
                    UPDATE SET title = s.title, description = s.description, completed = s.completed,
                               priority = s.priority, due_date = s.due_date, updated_at = CURRENT_TIMESTAMP
                WHEN NOT MATCHED THEN
                    INSERT (id, title, description, completed, priority, due_date)
                    VALUES (s.id, s.title, s.description, s.completed, s.priority, s.due_date)
            """, {
                "tid": task_dict["id"],
                "t_title": task_dict["title"],
                "t_desc": task_dict["description"],
                "t_comp": 1 if task_dict["completed"] else 0,
                "t_prio": task_dict["priority"],
                "t_due": task_dict["due_date"]
            })
            self.connection.commit()
        except Exception as e:
            print(f"❌ Oracle Task Save Error: {e}")
        finally:
            cursor.close()

    def get_all_finance(self) -> List[Dict]:
        """Fetch all finance records from Oracle"""
        if not self.is_connected: return []
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT id, amount, category, description, trans_type, trans_date FROM ZENITH_FINANCE ORDER BY trans_date DESC")
            rows = cursor.fetchall()
            return [{"id": r[0], "amount": r[1], "category": r[2], "description": r[3], "transaction_type": r[4], "date": r[5]} for r in rows]
        except Exception as e:
            print(f"❌ Oracle Finance Fetch Error: {e}")
            return []
        finally:
            cursor.close()

    def get_all_workspaces(self) -> List[Dict]:
        """Fetch workspace metadata from Oracle"""
        if not self.is_connected: return []
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT id, name, description, icon, color FROM ZENITH_WORKSPACES")
            rows = cursor.fetchall()
            return [{"id": r[0], "name": r[1], "description": r[2], "icon": r[3], "color": r[4]} for r in rows]
        except Exception as e:
            print(f"❌ Oracle Workspace Fetch Error: {e}")
            return []
        finally:
            cursor.close()

    def get_all_tasks(self) -> List[Dict]:
        """Fetch all tasks from Oracle"""
        if not self.is_connected: return []
        
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT id, title, description, completed, priority, due_date FROM ZENITH_TASKS")
            rows = cursor.fetchall()
            tasks = []
            for r in rows:
                tasks.append({
                    "id": r[0], "title": r[1], "description": r[2].read() if hasattr(r[2], 'read') else r[2],
                    "completed": bool(r[3]), "priority": r[4], "due_date": r[5]
                })
            return tasks
        except Exception as e:
            print(f"❌ Oracle Fetch Error: {e}")
            return []
        finally:
            cursor.close()

    def save_finance(self, trans_dict: Dict):
        """Save finance record to Oracle"""
        if not self.is_connected: return
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO ZENITH_FINANCE (id, amount, category, description, trans_type, trans_date)
                VALUES (:id, :amt, :cat, :desc, :type, :dt)
            """, {
                "id": trans_dict["id"], "amt": trans_dict["amount"], "cat": trans_dict["category"],
                "desc": trans_dict["description"], "type": trans_dict["transaction_type"], "dt": trans_dict["date"]
            })
            self.connection.commit()
        except Exception as e:
            print(f"❌ Oracle Finance Save Error: {e}")
        finally:
            cursor.close()
