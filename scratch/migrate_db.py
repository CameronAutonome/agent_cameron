import sqlite3
from pathlib import Path

db_path = Path("runs/runs.db")
if not db_path.exists():
    print(f"Database not found at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE runs ADD COLUMN blackboard_json TEXT NOT NULL DEFAULT '{}';")
        conn.commit()
        print("Column blackboard_json added successfully.")
    except Exception as e:
        print(f"Error: {e}")
    conn.close()
