import logging
from pathlib import Path
from typing import Dict, Any, Optional

from server.run_store import RunStore
from server.ollama_client import OllamaClient
from server.aspiration_engine import AspirationEngine
from server.workflow_registry import register_workflow

logger = logging.getLogger("AspirationWorkflow")

@register_workflow("aspiration")
def run_aspiration_workflow(
    repo_root: Path,
    run_store: RunStore,
    ollama: OllamaClient,
    run_id: str,
    inputs: Dict[str, Any]
) -> None:
    """
    Workflow for initiating new sovereign missions.
    """
    import asyncio
    
    async def _run():
        run_store.update_run(run_id, status="running")
        run_store.append_log(run_id, "🚀 Running Aspiration Engine to synthesize new mission...")
        
        aspiration_engine = AspirationEngine(repo_root, ollama)
        mission = await aspiration_engine.synthesize_new_mission()
        
        if mission:
            run_store.append_log(run_id, f"✅ Mission Synthesized: {mission['title']} ({mission['mission_id']})")
            run_store.update_run(run_id, status="succeeded", artifacts={"mission_data": mission})
            
            # Optionally trigger the first task automatically
            # ...
        else:
            run_store.update_run(run_id, status="failed", error="Failed to synthesize mission.")

    asyncio.run(_run())
