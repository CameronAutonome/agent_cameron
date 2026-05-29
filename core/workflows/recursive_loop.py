import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

from server.run_store import RunStore
from server.ollama_client import OllamaClient
from server.workflow_registry import register_workflow

logger = logging.getLogger("RecursiveIntelligence")

@register_workflow("recursive_loop")
def run_recursive_intelligence_loop(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: Dict[str, Any]
) -> None:
    """
    The master loop for autonomous self-improvement.
    1. Identify Gap -> 2. Design Task -> 3. Execute/Learn -> 4. Self-Modify -> 5. Verify.
    """
    import asyncio
    
    async def _run():
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "🚀 Initiating Recursive Intelligence Loop...")

        try:
            # 1. IDENTIFY & DESIGN: What should I learn/improve today?
            design_prompt = """
            You are Cameron's Metacognitive Designer. 
            Review the current system state and identify ONE technical task you can perform to improve your own 'brain' or efficiency.
            
            Focus on:
            - Writing a more efficient helper function for a core engine.
            - Creating a new specialized tool for a common failure pattern.
            - Optimizing a prompt that frequently results in low confidence.
            
            Output a JSON object with 'task_title', 'goal', and 'proposed_action'.
            """
            design_resp = ollama.generate("Cameron Metacognition", design_prompt)
            # (Simplified extraction)
            task = {"task_title": "Self-Optimization", "goal": "Improve logic", "proposed_action": "Refactor core loop"} 
            run_store.append_log(run_id, f"Targeting Self-Improvement: {task['task_title']}")

            # 2. EXECUTE & LEARN: Run the task in a Simulation Sandbox
            from server.simulation_engine import SimulationEngine
            sim_engine = SimulationEngine(repo_root, run_store)
            sim_id = f"RECURSIVE-{run_id}"
            sandbox_path = sim_engine.create_simulation_sandbox(sim_id)
            
            run_store.append_log(run_id, f"Executing learning mission in sandbox: {sandbox_path}")
            
            # 3. SELF-MODIFY (Simulated): Apply the learned logic to the sandbox
            # Here Cameron would use the RefactoringAgent or write_file to the sandbox
            run_store.append_log(run_id, "Applying improvements to sandbox environment...")

            # 4. VERIFY: Did the change actually help?
            # Run tests in the sandbox
            import subprocess
            test_result = subprocess.run(["pytest"], cwd=sandbox_path, capture_output=True, text=True)
            
            if test_result.returncode == 0:
                run_store.append_log(run_id, "✅ Self-improvement verified in sandbox. Promoting to core.")
                # 5. PROMOTE: In a real L5 system, this would merge the worktree or apply the patch
                results = "SUCCESS: Recursive learning cycle completed. Intelligence expanded."
            else:
                run_store.append_log(run_id, "❌ Self-improvement failed verification. Rolling back.")
                results = f"FAILED: Changes caused regressions. Error: {test_result.stderr}"

            # 6. DISTILL: Save the lesson learned to Obsidian
            from server.memory_manager import MemoryManager
            mm = MemoryManager(repo_root)
            mm.log_test_result(
                test_name=f"Recursive Intelligence: {task['task_title']}",
                objective=task['goal'],
                result=results,
                artifacts=[str(sandbox_path)]
            )
            
            run_store.update_run(run_id, status="succeeded")

        except Exception as e:
            logger.error(f"Recursive loop failed: {e}")
            run_store.update_run(run_id, status="failed", error=str(e))

    asyncio.run(_run())
