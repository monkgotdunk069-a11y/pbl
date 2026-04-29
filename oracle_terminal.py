"""
Zenith Oracle Terminal - Python Powered
Alternative to SQL*Plus for querying the Zenith Database
"""

import oracledb
import sys
import os

# Configuration (Matches oracle_db.py)
config = {
    "user": "SYSTEM",
    "password": "010820",
    "dsn": "localhost:1521/xe"
}

def run_terminal():
    print("="*50)
    print("🚀 ZENITH ORACLE TERMINAL (NATIVE PYTHON)")
    print("="*50)
    print("Commands: 'exit' to quit | 'clear' to clear screen")
    print("Note: Ensure your Oracle DB Server is running on localhost:1521\n")
    
    try:
        # Connect with fallback
        try:
            conn = oracledb.connect(user=config["user"], password=config["password"], dsn=config["dsn"])
        except:
            conn = oracledb.connect(user=config["user"], password=config["password"], dsn=config["dsn"].replace("/xe", "/XEPDB1"))
            
        cursor = conn.cursor()
        print(f"✅ Connected to: {config['dsn']} as {config['user']}\n")
        
        while True:
            try:
                query = input("ZENITH_SQL> ").strip()
                
                if not query: continue
                if query.lower() in ['exit', 'quit']: break
                
                # Strip trailing semicolon for oracledb compatibility
                if query.endswith(';'):
                    query = query[:-1].strip()

                if query.lower() == 'clear':
                    os.system('cls' if os.name == 'nt' else 'clear')
                    continue

                # Execute
                cursor.execute(query)
                
                # Fetch if SELECT
                if query.lower().startswith("select"):
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    
                    if not rows:
                        print("No records found.")
                    else:
                        # Simple formatting
                        header = " | ".join(columns)
                        print("-" * len(header))
                        print(header)
                        print("-" * len(header))
                        for row in rows:
                            print(" | ".join(str(val) for val in row))
                        print("-" * len(header))
                        print(f"Total: {len(rows)} records")
                else:
                    conn.commit()
                    print("✅ Command executed successfully and committed.")
                    
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit.")
            except Exception as e:
                print(f"❌ SQL Error: {e}")
                
    except Exception as e:
        print(f"❌ Connection Failed: {e}")
        print("\nPossible Issues:")
        print("1. Oracle Database XE is not installed or running.")
        print("2. The username/password in this script doesn't match your DB.")
        print("3. Port 1521 is blocked or used by another service.")
        
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    run_terminal()
