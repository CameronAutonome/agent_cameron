from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4
import shutil

from server.database import RunRecord, init_db


class RunStore:
    def __init__(self, repo_root: Path, runs_dir_name: str = "runs") -> None:
        self.repo_root = repo_root
        self.runs_dir = repo_root / runs_dir_name
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize SQLite database
        self.db_path = self.runs_dir / "runs.db"
        self.Session = init_db(self.db_path)

    def create_run(self, workflow: str, inputs: dict[str, Any]) -> dict[str, Any]:
        run_id = uuid4().hex
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        # Generate a human-readable name from quatrain or prompt
        quatrain = inputs.get("quatrain", "")
        prompt = inputs.get("prompt", "")
        
        if quatrain:
            mission_name = quatrain.upper()
        else:
            mission_name = self._generate_mission_name(prompt)

        with self.Session() as session:
            record = RunRecord(
                id=run_id,
                name=mission_name,
                workflow=workflow,
                status="queued"
            )
            record.inputs = inputs
            session.add(record)
            session.commit()
            return record.to_dict()

    def list_runs(self) -> list[dict[str, Any]]:
        with self.Session() as session:
            records = session.query(RunRecord).order_by(RunRecord.created_at.desc()).all()
            return [r.to_dict() for r in records]

    def get_run(self, run_id: str) -> dict[str, Any]:
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                raise FileNotFoundError(f"Run '{run_id}' not found")
            return record.to_dict()

    def update_run(self, run_id: str, **fields: Any) -> dict[str, Any]:
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                raise FileNotFoundError(f"Run '{run_id}' not found")
            
            # Special handling for artifacts as it's a property
            if "artifacts" in fields:
                record.artifacts = fields.pop("artifacts")
            
            # Special handling for inputs as it's a property
            if "inputs" in fields:
                record.inputs = fields.pop("inputs")
            
            # Special handling for blackboard as it's a property
            if "blackboard" in fields:
                record.blackboard = fields.pop("blackboard")

            for key, value in fields.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            
            record.updated_at = datetime.utcnow()
            session.commit()
            return record.to_dict()

    def append_log(self, run_id: str, message: str) -> None:
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                return # Should we raise error here? Current implementation doesn't.
            
            timestamp = datetime.utcnow().isoformat() + "Z"
            new_log_entry = f"[{timestamp}] {message}\n"
            record.log = (record.log or "") + new_log_entry
            record.updated_at = datetime.utcnow()
            session.commit()

    def update_blackboard(self, run_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        """Atomically update the blackboard for a run."""
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                raise FileNotFoundError(f"Run '{run_id}' not found")
            
            state = record.blackboard
            state.update(updates)
            record.blackboard = state
            record.updated_at = datetime.utcnow()
            session.commit()
            return record.blackboard

    def get_blackboard(self, run_id: str) -> dict[str, Any]:
        """Get the current blackboard state for a run."""
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                raise FileNotFoundError(f"Run '{run_id}' not found")
            return record.blackboard

    def write_artifact_json(self, run_id: str, filename: str, payload: Any) -> str:
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        path = run_dir / filename
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        
        # Update artifacts mapping in DB
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if record:
                artifacts = record.artifacts
                artifacts[filename] = str(path.relative_to(self.repo_root))
                record.artifacts = artifacts
                session.commit()
        
        return str(path.relative_to(self.repo_root))

    def write_artifact_text(self, run_id: str, filename: str, content: str) -> str:
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        path = run_dir / filename
        path.write_text(content, encoding="utf-8")
        
        # Update artifacts mapping in DB
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if record:
                artifacts = record.artifacts
                artifacts[filename] = str(path.relative_to(self.repo_root))
                record.artifacts = artifacts
                session.commit()
        
        return str(path.relative_to(self.repo_root))

    def delete_run(self, run_id: str) -> None:
        """Delete a run from DB and its artifacts from disk."""
        with self.Session() as session:
            record = session.query(RunRecord).filter(RunRecord.id == run_id).first()
            if not record:
                raise FileNotFoundError(f"Run '{run_id}' not found")
            session.delete(record)
            session.commit()
        
        # Remove the run directory and all its contents
        run_dir = self.runs_dir / run_id
        if run_dir.exists():
            shutil.rmtree(run_dir)

    def _generate_mission_name(self, prompt: str) -> str:
        """Generate a human-readable mission name from the prompt."""
        if not prompt:
            return "Untitled Mission"
        
        name = prompt[:50].strip()
        words_to_remove = ["the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "have", "has", "had", "do", "does", "did", "will", "would", "could", "should", "may", "might", "can", "must", "shall"]
        
        words = name.split()
        filtered_words = [word for word in words if word.lower() not in words_to_remove and len(word) > 2]
        
        if not filtered_words:
            return "Untitled Mission"
        
        mission_name = " ".join(filtered_words[:4])
        mission_name = " ".join(word.capitalize() for word in mission_name.split())
        
        if len(prompt) > 50:
            mission_name += "..."
        
        return mission_name
