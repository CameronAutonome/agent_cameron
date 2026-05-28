from pathlib import Path
from datetime import datetime
import json
from typing import Any, Dict, Optional, List

class AuditLog:
    """
    Permanent record of all state changes made by the agent.
    Ensures transparency and traceability for autonomous operations.
    """

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.log_file = self.repo_root / "core" / "audit_log.jsonl"

        # Ensure the log file exists
        if not self.log_file.exists():
            self.log_file.touch()

    def log_action(self, action: str, params: Dict[str, Any], status: str, error_msg: Optional[str] = None):
        """
        Writes a state-change event to the audit log in JSONL format.
        """
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "action": action,
            "params": params,
            "status": status,
            "error": error_msg
        }

        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception as e:
            # We print to stderr since we can't let a logging failure crash the system
            print(f"CRITICAL ERROR: Could not write to audit log: {e}")

    def get_recent_logs(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Retrieves the most recent log entries.
        """
        logs = []
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    logs.append(json.loads(line))
            return logs[-limit:]
        except Exception as e:
            print(f"Error reading audit log: {e}")
            return []
