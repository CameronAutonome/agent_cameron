import sqlite3
import os
from pathlib import Path

db_path = Path(r"c:\Docs\New_Cameron\runs\runs.db")
if not db_path.exists():
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("SELECT id, name, workflow, status, created_at FROM runs ORDER BY created_at DESC LIMIT 5;")
    rows = cursor.fetchall()
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Workflow: {row[2]} | Status: {row[3]} | Created: {row[4]}")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
