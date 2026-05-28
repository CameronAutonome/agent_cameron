from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from database import RunRecord, init_db
from server_config import settings

def migrate():
    repo_root = settings.repo_root
    runs_dir = repo_root / settings.runs_dir
    db_path = runs_dir / "runs.db"
    
    print(f"🚀 Starting migration to SQLite...")
    print(f"📂 Runs directory: {runs_dir}")
    print(f"🗄️ Database path: {db_path}")

    Session = init_db(db_path)
    
    # Iterate through subdirectories in runs/
    count = 0
    for run_id_dir in runs_dir.iterdir():
        if not run_id_dir.is_dir():
            continue
        
        run_json_path = run_id_dir / "run.json"
        if not run_json_path.exists():
            continue
            
        try:
            print(f"📄 Migrating run: {run_id_dir.name}")
            run_data = json.loads(run_json_path.read_text(encoding="utf-8"))
            
            log_path = run_id_dir / "log.txt"
            log_content = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
            
            with Session() as session:
                # Check if already exists
                existing = session.query(RunRecord).filter(RunRecord.id == run_data["id"]).first()
                if existing:
                    print(f"⚠️ Run {run_data['id']} already exists in DB, skipping.")
                    continue
                
                # Convert ISO strings to datetime objects
                created_at = datetime.fromisoformat(run_data["created_at"].replace("Z", "+00:00"))
                updated_at = datetime.fromisoformat(run_data["updated_at"].replace("Z", "+00:00"))
                
                record = RunRecord(
                    id=run_data["id"],
                    name=run_data.get("name", "Untitled Mission"),
                    workflow=run_data["workflow"],
                    status=run_data["status"],
                    created_at=created_at,
                    updated_at=updated_at,
                    error=run_data.get("error"),
                    log=log_content
                )
                record.inputs = run_data.get("inputs", {})
                record.artifacts = run_data.get("artifacts", {})
                
                session.add(record)
                session.commit()
                count += 1
        except Exception as e:
            print(f"❌ Error migrating {run_id_dir.name}: {e}")

    print(f"✅ Migration complete! Migrated {count} runs.")

if __name__ == "__main__":
    migrate()
