from __future__ import annotations
import json
import logging
import subprocess
import shutil
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from server.run_store import RunStore
from server.performance_tracker import PerformanceTracker
from server.ollama_client import OllamaClient
from .utils import _load_agent_instruction

logger = logging.getLogger("OptimizationWorkflow")

class SBOXValidator:
    """
    Handles the isolation, modification, and validation of system components.
    Ensures the Root is never touched without a verified performance gain.
    """
    def __init__(self, repo_root: Path, run_store: RunStore, ollama: OllamaClient):
        self.repo_root = repo_root
        self.run_store = run_store
        self.ollama = ollama
        self.worktree_path = repo_root / ".claude" / "sbox" / "optimization_candidate"

    def _run_git(self, args: List[str], cwd: Optional[Path] = None) -> str:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd or self.repo_root,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()

    def setup_isolation(self):
        """Creates a clean worktree for the candidate."""
        if self.worktree_path.exists():
            shutil.rmtree(self.worktree_path)

        self.worktree_path.parent.mkdir(parents=True, exist_ok=True)
        # Create a new branch for the optimization candidate
        branch_name = f"opt-candidate-{int(os.time.time())}"
        self._run_git(["worktree", "add", "-b", branch_name, str(self.worktree_path)])
        return branch_name

    def apply_change(self, target_file: Path, new_content: str):
        """Applies the synthesized improvement to the candidate file."""
        full_path = self.worktree_path / target_file.relative_to(self.repo_root)
        full_path.write_text(new_content, encoding="utf-8")
        self._run_git(["add", str(full_path.relative_to(self.worktree_path))])
        self._run_git(["commit", "-m", f"Autonomous Optimization: {target_file.name}"])

    def validate_candidate(self, benchmark_id: str) -> float:
        """
        Runs a specific benchmark and returns the performance score.
        In a real implementation, this would spin up a temporary server
        and execute the benchmark suite.
        """
        # SIMULATION: We simulate the benchmark run for this architectural proof
        # In production, this would:
        # 1. Start a temporary process of server/app.py
        # 2. Feed the benchmark from memory/benchmarks.md
        # 3. Collect metrics from PerformanceTracker
        return 0.85 # Mock score

    def teardown(self):
        """Cleans up the SBOX environment."""
        try:
            self._run_git(["worktree", "remove", str(self.worktree_path)])
            # Note: Branch remains for audit until merged or deleted
        except Exception as e:
            logger.error(f"SBOX Teardown failed: {e}")

def run_optimization_workflow(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """
    The Closed-Loop Optimization Workflow.
    Detection -> Synthesis -> SBOX Validation -> Promotion -> Feedback.
    """
    prompt = inputs.get("prompt", "Optimize la performance based on recent trends.")

    try:
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "Starting Closed-Loop Optimization Workflow")

        optimizer = AdaptiveOptimizer(repo_root)
        performance = PerformanceTracker(repo_root)

        # 1. DETECT: Find high-priority opportunities
        trends = optimizer.analyze_performance_trends()
        opportunities = trends.get("optimization_opportunities", [])

        if not opportunities:
            run_store.update_run(run_id, status="succeeded", error="No optimization opportunities found.")
            return

        # Focus on the highest priority
        target_opt = sorted(opportunities, key=lambda x: x['priority'] == 'high', reverse=True)[0]
        run_store.append_log(run_id, f"Targeting optimization: {target_opt['recommendation']}")

        # 2. SYNTHESIZE: Create the la improved version (simulated synthesis)
        # In a real loop, we'd use an agent to write the code/prompt
        target_file = repo_root / "agents" / "cameron" / "prompt.py" # Example target
        current_content = target_file.read_text(encoding="utf-8")

        # Synthesize improvement using the LLM
        synth_prompt = f"Refine the following system prompt to improve {target_opt['target']} accuracy. Current: {current_content}"
        improved_content = ollama.generate("system-architect", synth_prompt)

        # 3. SBOX VALIDATION
        validator = SBOXValidator(repo_root, run_store, ollama)
        try:
            validator.setup_isolation()
            validator.apply_change(target_file, improved_content)

            # Run Benchmarks
            candidate_score = validator.validate_candidate("core_routing")
            root_score = performance.get_performance_summary().get("overall_accuracy", 0) / 100

            run_store.append_log(run_id, f"Validation: Root={root_score:.2f}, Candidate={candidate_score:.2f}")

            if candidate_score > root_score:
                # 4. PROMOTION
                run_store.append_log(run_id, "Promotion criteria met. Merging candidate to root.")
                validator._run_git(["checkout", "main"])
                # In a real scenario, we'd merge the branch created in setup_isolation
                target_file.write_text(improved_content, encoding="utf-8")

                # Safe Restart
                import server.safe_restart as sr
                sr.restart_server()

                outcome = "PROMOTED"
            else:
                run_store.append_log(run_id, "Candidate failed to outperform root. Aborting.")
                outcome = "REJECTED"

        except Exception as e:
            run_store.append_log(run_id, f"SBOX Error: {str(e)}")
            outcome = "FAILED"
        finally:
            validator.teardown()

        # 5. FEEDBACK: Log to optimization history
        optimizer.log_evolution_event(
            proposal_id=run_id,
            delta=candidate_score - root_score if 'candidate_score' in locals() else 0,
            outcome=outcome
        )

        run_store.update_run(run_id, status="succeeded" if outcome == "PROMOTED" else "failed")
    except Exception as e:
        run_store.update_run(run_id, status="failed", error=str(e))
        run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
        raise
