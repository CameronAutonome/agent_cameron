from __future__ import annotations
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

from server.performance_tracker import PerformanceTracker
from server.life_sync_engine import LifeSyncEngine
from server.blocker_resolution_engine import BlockerResolutionEngine
from server.run_store import RunStore

logger = logging.getLogger("SystemPulse")

class PulseSnapshot:
    """Structured snapshot of the system's operational state."""
    def __init__(self, data: Dict[str, Any]):
        self.timestamp = datetime.now().isoformat()
        self.data = data
        self.performance = data.get("performance", {})
        self.life_sync = data.get("life_sync", [])
        self.blockers = data.get("blockers", [])
        self.health = data.get("health", {})
        self.gmail_signals = data.get("gmail_signals", [])
        self.run_failures = data.get("run_failures", [])

    def __repr__(self):
        return f"<PulseSnapshot timestamp={self.timestamp} gaps={len(self.life_sync) + len(self.blockers)}>"

class SystemPulse:
    """Aggregates state from various hooks into a singular PulseSnapshot."""
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.performance = PerformanceTracker(repo_root)
        self.life_sync = LifeSyncEngine(repo_root)
        self.blocker_resolver = BlockerResolutionEngine(repo_root)
        self.run_store = RunStore(repo_root)

    async def capture(self, gmail_agent: Any = None, startup_service: Any = None) -> PulseSnapshot:
        """Captures the current system pulse."""
        logger.info("Capturing system pulse...")

        # 1. Performance Metrics
        perf_summary = self.performance.get_performance_summary()

        # 2. Life-Sync Triggers
        active_triggers = self.life_sync.get_active_triggers()

        # 3. Stale Blockers
        blockers = self.blocker_resolver.get_stale_blockers()

        # 4. Gmail Signals (Optional dependency)
        gmail_signals = []
        if gmail_agent:
            try:
                gmail_signals = await gmail_agent.detect_signals(20)
            except Exception as e:
                logger.warning(f"Pulse failed to capture Gmail signals: {e}")

        # 5. System Health
        health = {}
        if startup_service:
            try:
                health = await startup_service.check_system_health()
            except Exception as e:
                logger.warning(f"Pulse failed to capture system health: {e}")

        # 6. Run Failures (Recent autonomous failures)
        run_failures = []
        all_runs = self.run_store.list_runs()
        for run in all_runs:
            detail = self.run_store.get_run(run["id"])
            if detail.get("status") == "failed":
                run_failures.append({
                    "id": run["id"],
                    "workflow": run["workflow"],
                    "error": detail.get("error")
                })
        # Only keep the last 10 failures for the snapshot
        run_failures = run_failures[-10:]

        # 7. Memory Debt (Active Mode addition)
        memory_debt = self._calculate_memory_debt()
        
        # 8. Learned Insights (For simulation triggers)
        from server.learning_system import LearningSystem
        learning_system = LearningSystem(self.repo_root)
        distilled_insights = [k for k in learning_system.index.keys() if learning_system.index[k].get("confidence", 0) >= 9]

        snapshot_data = {
            "performance": perf_summary,
            "life_sync": active_triggers,
            "blockers": blockers,
            "gmail_signals": gmail_signals,
            "health": health,
            "run_failures": run_failures,
            "memory_debt": memory_debt,
            "distilled_insights": distilled_insights
        }

        return PulseSnapshot(snapshot_data)

    def _calculate_memory_debt(self) -> Dict[str, Any]:
        """Calculates the current state of memory updates."""
        today_str = datetime.now().strftime('%Y-%m-%d')
        daily_note = self.repo_root / "memory" / "daily_notes" / f"{today_str}.md"

        # Debt exists if no daily note is created or if there are many logs
        exists = daily_note.exists()

        # Check volume of logs in run_store for today
        today_logs_count = 0
        all_runs = self.run_store.list_runs()
        for run in all_runs:
            detail = self.run_store.get_run(run["id"])
            # This is a simplification; in production we'd check timestamps of log entries
            today_logs_count += 1

        return {
            "daily_note_exists": exists,
            "log_volume": today_logs_count,
            "needs_distillation": not exists or today_logs_count > 20
        }
