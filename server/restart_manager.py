import json
import time
from pathlib import Path
from typing import Tuple

class RestartManager:
    """
    Manages autonomous server restarts to prevent infinite loops.
    MANDATE: Max 3 autonomous restarts per window. Subsequent attempts require Odin's approval.
    """
    def __init__(self, repo_root: Path, max_restarts: int = 3, window_seconds: int = 600):
        self.repo_root = repo_root
        self.log_file = repo_root / ".restart_tracker.json"
        self.max_restarts = max_restarts
        self.window_seconds = window_seconds

    def _load_log(self) -> list:
        if not self.log_file.exists():
            return []
        try:
            return json.loads(self.log_file.read_text())
        except:
            return []

    def _save_log(self, restarts: list):
        self.log_file.write_text(json.dumps(restarts))

    def can_restart(self) -> Tuple[bool, str]:
        """Checks if a restart is allowed based on the policy."""
        now = time.time()
        restarts = self._load_log()
        
        # Filter restarts within the window
        recent_restarts = [ts for ts in restarts if now - ts < self.window_seconds]
        
        if len(recent_restarts) >= self.max_restarts:
            return False, f"Restart limit reached ({self.max_restarts} restarts in {self.window_seconds}s). Manual intervention required."
        
        return True, "ok"

    def record_restart(self):
        """Records a new restart event."""
        now = time.time()
        restarts = self._load_log()
        restarts.append(now)
        # Keep log clean
        recent_restarts = [ts for ts in restarts if now - ts < self.window_seconds * 2]
        self._save_log(recent_restarts)
