import logging
from pathlib import Path
from typing import Dict, Any, Optional

from server.run_store import RunStore
from server.ollama_client import OllamaClient
from server.simulation_engine import SimulationEngine
from server.workflow_registry import register_workflow

logger = logging.getLogger("SimulationWorkflow")

@register_workflow("simulation")
def run_simulation_workflow(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: Dict[str, Any]
) -> None:
    """
    Workflow for running safe proactive simulations using Git Worktrees.
    """
    import asyncio
    
    async def _run():
        try:
            scenario = inputs.get("prompt", "Simulate a general system improvement.")
            run_store.update_run(run_id, status="running")

            sim_engine = SimulationEngine(repo_root, run_store)
            result = await sim_engine.run_proactive_simulation(scenario, run_id, ollama)

            if result["status"] == "completed":
                from server.memory_manager import MemoryManager
                mm = MemoryManager(repo_root)
                mm.log_test_result(
                    test_name=f"Simulation: {scenario[:30]}...",
                    objective=scenario,
                    result=f"Safe to promote: {result['safe_to_promote']}",
                    artifacts=[result["sandbox_path"], "simulation_analysis.md"]
                )
                run_store.update_run(run_id, status="succeeded", artifacts={"analysis": "simulation_analysis.md"})
            else:
                run_store.update_run(run_id, status="failed", error=result.get("error"))
        except Exception as e:
            run_store.update_run(run_id, status="failed", error=str(e))
            run_store.append_log(run_id, f"CRITICAL FAILURE: {str(e)}")
            raise

    asyncio.run(_run())
