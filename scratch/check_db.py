import sqlite3
from pathlib import Path

db_path = Path("runs/runs.db")
if not db_path.exists():
    print(f"Database not found at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(runs);")
    columns = cursor.fetchall()
    for col in columns:
        print(col)
    conn.close()
