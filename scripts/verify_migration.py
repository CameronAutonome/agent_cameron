from pathlib import Path
from sqlalchemy import create_engine, text
from server.database import get_engine

def verify():
    db_path = Path("server/cameron.db")
    engine = get_engine(db_path)

    with engine.connect() as conn:
        print("--- User Profile ---")
        result = conn.execute(text("SELECT * FROM user_profiles"))
        for row in result: print(row)

        print("\n--- Uniforms ---")
        result = conn.execute(text("SELECT * FROM uniforms"))
        for row in result: print(row)

        print("\n--- Schedule (First 5) ---")
        result = conn.execute(text("SELECT * FROM schedules LIMIT 5"))
        for row in result: print(row)

        print("\n--- Events ---")
        result = conn.execute(text("SELECT * FROM life_events"))
        for row in result: print(row)

if __name__ == "__main__":
    verify()
