from __future__ import annotations
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger("MissionGovernor")

class MissionGovernor:
    """Prevents autonomous runaway by managing mission deduplication, cooldowns, and loop breakers."""
    def __init__(self, run_store: Any):
        self.run_store = run_store
        self.cooldowns = {} # {workflow_name: last_execution_time}
        self.failure_counts = {} # {gap_id: count}
        self.COOLDOWN_PERIOD = timedelta(hours=1)
        self.MAX_AUTONOMOUS_ATTEMPTS = 3

    def is_duplicate(self, workflow: str, prompt: str) -> bool:
        """Checks if a mission with similar intent is already in progress."""
        all_runs = self.run_store.list_runs()
        for run in all_runs:
            detail = self.run_store.get_run(run["id"])
            if detail.get("status") == "running" and run["workflow"] == workflow:
                # Simple prompt similarity check (could be improved with semantic embedding)
                if prompt.lower() in detail.get("inputs", {}).get("prompt", "").lower():
                    return True
        return False

    def check_cooldown(self, workflow: str) -> bool:
        """Returns True if the workflow is currently in cooldown."""
        last_run = self.cooldowns.get(workflow)
        if last_run and (datetime.now() - last_run) < self.COOLDOWN_PERIOD:
            return True
        return False

    def record_execution(self, workflow: str):
        """Marks a workflow as executed to start cooldown."""
        self.cooldowns[workflow] = datetime.now()

    def register_failure(self, gap_id: str) -> int:
        """Increments failure count for a gap and returns the current count."""
        self.failure_counts[gap_id] = self.failure_counts.get(gap_id, 0) + 1
        return self.failure_counts[gap_id]

    def reset_failure(self, gap_id: str):
        """Resets failure count after a successful resolution."""
        if gap_id in self.failure_counts:
            del self.failure_counts[gap_id]

    def should_downgrade_gradient(self, gap_id: str) -> bool:
        """Determines if a gap should be downgraded to L2 (Proposal) due to repeated failure."""
        return self.failure_counts.get(gap_id, 0) >= self.MAX_AUTONOMOUS_ATTEMPTS
