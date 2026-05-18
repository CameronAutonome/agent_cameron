import sqlite3
from pathlib import Path

db_path = Path(r"c:\Docs\New_Cameron\runs\runs.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("SELECT id, name, workflow, status, created_at, inputs_json FROM runs WHERE inputs_json LIKE '%Autonomous Trigger%' ORDER BY created_at DESC LIMIT 5;")
    rows = cursor.fetchall()
    if not rows:
        print("No autonomous missions found.")
    for row in rows:
        print(f"ID: {row[0]} | Workflow: {row[2]} | Status: {row[3]} | Created: {row[4]}")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
