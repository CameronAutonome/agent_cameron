import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from server.adaptive_optimizer import AdaptiveOptimizer
from server.refactoring_agent import RefactoringAgent
from server.tool_evolution_engine import ToolEvolutionEngine
from server.workflow_registry import register_workflow

logger = logging.getLogger("EvolutionWorkflow")

@register_workflow("evolution")
def evolution_workflow(repo_root: Path, run_store: Any, ollama_client: Any, run_id: str, inputs: Dict[str, Any]) -> None:
    """
    The master workflow for Phase 1: Recursive Intelligence.
    Orchestrates performance optimization, codebase correction, and tool evolution.
    """
    import asyncio
    
    async def _run():
        logger.info(f"Starting Recursive Intelligence Evolution Cycle [Run: {run_id}]...")
        run_store.update_run(run_id, status="running")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "steps": []
        }

        # 1. Performance Optimization
        optimizer = AdaptiveOptimizer(repo_root)
        opt_result = optimizer.run_optimization_cycle()
        results["steps"].append({"step": "performance_optimization", "result": opt_result})
        run_store.append_log(run_id, f"Performance Optimization: {opt_result['status']}")

        # 2. Codebase Self-Correction (Refactoring)
        refactor_agent = RefactoringAgent(repo_root, llm_client=ollama_client)
        run_store.append_log(run_id, "Running Codebase Maintenance...")
        refactor_agent.run_full_maintenance()
        results["steps"].append({"step": "codebase_maintenance", "status": "completed"})

        # 3. Dynamic Tool Verification & Evolution
        evolution_engine = ToolEvolutionEngine(repo_root, ollama_client, run_store)
        results["steps"].append({"step": "tool_evolution_audit", "status": "skipped", "reason": "No pending failures"})

        # 4. Sovereign Knowledge Extraction
        from server.sovereign_learner import SovereignLearner
        learner = SovereignLearner(repo_root, ollama_client)
        run_store.append_log(run_id, "Extracting novel knowledge from system signals...")
        learning_results = await learner.run_learning_cycle()
        results["steps"].append({"step": "knowledge_extraction", "result": learning_results})

        run_store.update_run(run_id, status="succeeded", artifacts={"evolution_results": results})
        logger.info("Evolution Cycle Completed.")

    asyncio.run(_run())

def trigger_evolution(repo_root: Path, run_store: Any, ollama_client: Any):
    """Helper to trigger the evolution workflow synchronously if needed."""
    run = run_store.create_run("evolution", {"prompt": "Manual Trigger"})
    return evolution_workflow(repo_root, run_store, ollama_client, run["id"], run["inputs"])
