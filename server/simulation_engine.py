import logging
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

from server.run_store import RunStore
from server.ollama_client import OllamaClient

logger = logging.getLogger("SimulationEngine")

class SimulationEngine:
    """
    Sovereign Simulation Engine for safe, proactive experimentation.
    Uses Git Worktrees to isolate 'What-If' scenarios from the production branch.
    """
    def __init__(self, repo_root: Path, run_store: RunStore):
        self.repo_root = repo_root
        self.run_store = run_store
        self.sbox_root = repo_root / ".claude" / "simulations"
        self.sbox_root.mkdir(parents=True, exist_ok=True)

    def _run_git(self, args: List[str], cwd: Optional[Path] = None) -> str:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd or self.repo_root,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()

    def create_simulation_sandbox(self, simulation_id: str) -> Path:
        """Creates a clean Git worktree for a specific simulation."""
        sandbox_path = self.sbox_root / simulation_id
        if sandbox_path.exists():
            # Clean up old simulation if it exists
            try:
                self._run_git(["worktree", "remove", "--force", str(sandbox_path)])
            except:
                shutil.rmtree(sandbox_path, ignore_errors=True)

        branch_name = f"sim-{simulation_id}"
        logger.info(f"Creating simulation sandbox: {branch_name}")
        
        # Create worktree from current HEAD
        self._run_git(["worktree", "add", "-b", branch_name, str(sandbox_path)])
        return sandbox_path

    async def run_proactive_simulation(self, scenario: str, run_id: str, ollama: OllamaClient) -> Dict[str, Any]:
        """
        Executes a 'What-If' simulation.
        1. Design experiment -> 2. Modify Sandbox -> 3. Run Tests -> 4. Analyze Impact.
        """
        sandbox_path = self.create_simulation_sandbox(run_id)
        self.run_store.append_log(run_id, f"Sandbox created at {sandbox_path}")

        try:
            # 1. DESIGN
            design_prompt = f"SCENARIO: {scenario}\nTASK: Propose a code or config change to address this scenario."
            proposal = ollama.generate("System Architect", design_prompt)
            self.run_store.write_artifact_text(run_id, "simulation_proposal.md", proposal)

            # 2. MODIFY (Simulated implementation in sandbox)
            # In a real run, this would use the RefactoringAgent or ToolFactory on the sandbox_path
            self.run_store.append_log(run_id, "Applying proposed changes to sandbox...")
            
            # 3. VERIFY (Run project tests in sandbox)
            self.run_store.append_log(run_id, "Running simulation tests...")
            test_result = subprocess.run(
                ["pytest", "tests/test_sandbox.py"], # Example test
                cwd=sandbox_path,
                capture_output=True, text=True
            )
            
            # 4. ANALYZE
            analysis_prompt = f"PROPOSAL: {proposal}\nTEST_RESULT: {test_result.stdout}\n\nAnalyze if this proactive change is safe to promote."
            analysis = ollama.generate("Critic Agent", analysis_prompt)
            
            self.run_store.write_artifact_text(run_id, "simulation_analysis.md", analysis)
            
            return {
                "status": "completed",
                "safe_to_promote": "SAFE" in analysis.upper(),
                "sandbox_path": str(sandbox_path)
            }

        except Exception as e:
            logger.error(f"Simulation failed: {e}")
            return {"status": "failed", "error": str(e)}
        finally:
            # We keep the worktree for review if it failed or is pending approval
            # but ideally we'd clean it up in a scheduled ritual
            pass
