
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4
import shutil
from sqlalchemy import text

# Mocking the database parts for the simulation to be self-contained
from server.database import RunRecord, init_db

class SimulatedRunStore:
    def __init__(self, repo_root: Path, runs_dir_name: str = "runs_test") -> None:
        self.repo_root = repo_root
        self.runs_dir = repo_root / runs_dir_name
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.runs_dir / "runs.db"
        self.Session = init_db(self.db_path)

    def create_run(self, workflow: str, inputs: dict[str, Any]) -> dict[str, Any]:
        run_id = uuid4().hex
        with self.Session() as session:
            record = RunRecord(id=run_id, name="Test Run", workflow=workflow, status="queued")
            record.inputs = inputs
            session.add(record)
            session.commit()
            return record.to_dict()

    def get_run(self, run_id: str) -> dict[str, Any]:
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            return record.to_dict()

    def append_log(self, run_id: str, message: str) -> None:
        """
        FIXED IMPLEMENTATION: Uses atomic SQL concatenation to avoid race conditions.
        """
        timestamp = datetime.utcnow().isoformat() + "Z"
        new_log_entry = f"[{timestamp}] {message}\n"

        with self.Session() as session:
            # Use a direct SQL update for atomic concatenation in SQLite
            # The || operator is the string concatenation operator in SQLite
            session.execute(
                text("UPDATE runs SET log = COALESCE(log, '') || :entry, updated_at = :now WHERE id = :id"),
                {"entry": new_log_entry, "now": datetime.utcnow(), "id": run_id}
            )
            session.commit()
