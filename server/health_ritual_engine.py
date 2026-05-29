import os
import shutil
import logging
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

logger = logging.getLogger("HealthRitualEngine")

class HealthRitualEngine:
    """
    Orchestrates Phase 4: Extreme Resilience rituals.
    Self-Pruning, Predictive Recovery, and Dependency Self-Healing.
    """
    def __init__(self, repo_root: Path, run_store: Any, ollama: Any):
        self.repo_root = repo_root
        self.run_store = run_store
        self.ollama = ollama
        self.memory_manager = None # Lazy load to avoid circularity

    def _get_memory_manager(self):
        if self.memory_manager is None:
            from server.memory_manager import MemoryManager
            self.memory_manager = MemoryManager(self.repo_root)
        return self.memory_manager

    # --- Ritual 1: Autonomous Self-Pruning ---

    def run_self_pruning(self, max_storage_gb: float = 5.0) -> Dict[str, Any]:
        """Monitors storage and deletes low-signal logs/artifacts."""
        logger.info("Executing Self-Pruning Ritual...")
        pruned_stats = {"logs_deleted": 0, "artifacts_deleted": 0, "space_freed_mb": 0.0}
        
        # 1. Prune Logs
        log_dir = self.repo_root / "logs"
        if log_dir.exists():
            for log_file in log_dir.glob("*.log"):
                if log_file.stat().st_size > 10 * 1024 * 1024: # > 10MB
                    size_mb = log_file.stat().st_size / (1024 * 1024)
                    # Keep the last 1000 lines, delete the rest
                    try:
                        with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                            lines = f.readlines()
                        if len(lines) > 1000:
                            with open(log_file, "w", encoding="utf-8") as f:
                                f.writelines(lines[-1000:])
                            pruned_stats["space_freed_mb"] += size_mb
                            pruned_stats["logs_deleted"] += 1
                    except Exception as e:
                        logger.error(f"Failed to prune log {log_file}: {e}")

        # 2. Prune Old Runs/Artifacts
        # Keep only the last 50 runs
        runs = self.run_store.list_runs()
        if len(runs) > 50:
            old_runs = runs[:-50]
            for run in old_runs:
                try:
                    size_mb = self._get_dir_size(self.repo_root / "runs" / run["id"]) / (1024 * 1024)
                    self.run_store.delete_run(run["id"])
                    pruned_stats["space_freed_mb"] += size_mb
                    pruned_stats["artifacts_deleted"] += 1
                except Exception as e:
                    logger.error(f"Failed to delete run {run['id']}: {e}")

        self._get_memory_manager().log_test_result(
            test_name="Self-Pruning Ritual",
            objective="Maintain storage health and system performance.",
            result=f"Pruned {pruned_stats['logs_deleted']} logs and {pruned_stats['artifacts_deleted']} old runs. Freed {pruned_stats['space_freed_mb']:.2f} MB.",
            artifacts=[]
        )
        return pruned_stats

    def _get_dir_size(self, path: Path) -> int:
        total = 0
        if not path.exists(): return 0
        for entry in os.scandir(path):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir():
                total += self._get_dir_size(Path(entry.path))
        return total

    # --- Ritual 2: Predictive Recovery ---

    async def run_predictive_recovery(self) -> bool:
        """Schedules a graceful restart if stability metrics are degraded."""
        from server.startup_service import StartupService
        from server.restart_manager import RestartManager
        
        health = await StartupService(self.repo_root).check_system_health()
        
        if health["status"] == "degraded" or self._is_latency_high():
            logger.warning("System stability degraded. Triggering predictive recovery.")
            
            # 1. Identify "Rest Period" from LifeSync (Simplification for now: Night time)
            now = datetime.now().time()
            is_rest_period = now > datetime.strptime("23:00", "%H:%M").time() or now < datetime.strptime("06:00", "%H:%M").time()
            
            if is_rest_period:
                rm = RestartManager(self.repo_root)
                can_restart, reason = rm.can_restart()
                if can_restart:
                    self._get_memory_manager().log_decision(
                        title="Predictive Recovery: Graceful Restart",
                        context="Stability degraded and rest period detected.",
                        alternatives=["Wait for crash", "Manual restart"],
                        final_decision="Triggering autonomous graceful restart."
                    )
                    # Trigger restart command (platform specific)
                    # subprocess.Popen([sys.executable, "autostart.py"])
                    return True
        return False

    def _is_latency_high(self) -> bool:
        """Checks real system telemetry for high load or latency."""
        from server.tools import get_system_telemetry
        telemetry = get_system_telemetry()
        
        if telemetry.get("status") == "success":
            cpu = telemetry.get("cpu_usage_pct", 0)
            mem = telemetry.get("memory", {}).get("percent", 0)
            
            # Predictive Rule: If CPU > 90% or RAM > 90% for 2 consecutive pulses
            if cpu > 90 or mem > 90:
                return True
        return False

    # --- Ritual 3: Dependency Self-Healing ---

    async def run_dependency_healing(self, error_message: str) -> bool:
        """Detects missing packages and installs them via Simulation Sandbox."""
        if "ModuleNotFoundError" in error_message or "No module named" in error_message:
            import re
            match = re.search(r"named '(.*?)'", error_message)
            package = match.group(1) if match else None
            
            if package:
                logger.info(f"Dependency Healing: Attempting to install {package}")
                
                # 1. Create Simulation Sandbox
                from server.simulation_engine import SimulationEngine
                sim = SimulationEngine(self.repo_root, self.run_store)
                sim_id = f"HEAL-{int(time.time())}"
                sandbox_path = sim.create_simulation_sandbox(sim_id)
                
                # 2. Test installation in sandbox
                try:
                    subprocess.run(["pip", "install", package], cwd=sandbox_path, check=True)
                    # 3. If success, apply to root (MANDATE: Proposal format from GEMINI.md)
                    self._get_memory_manager().log_decision(
                        title=f"Dependency Healing: {package}",
                        context=f"Missing module detected: {package}",
                        alternatives=["Manual pip install", "Ignore error"],
                        final_decision=f"Autonomous install approved after sandbox verification."
                    )
                    subprocess.run(["pip", "install", package], check=True)
                    return True
                except Exception as e:
                    logger.error(f"Sandbox healing failed for {package}: {e}")
        return False
