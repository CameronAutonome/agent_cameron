import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger("ShadowSwarm")

class ShadowSwarmEngine:
    """Orchestrates parallel 'Shadow' missions for contrarian analysis and alternative strategies."""
    
    def __init__(self, repo_root: Path, run_store: Any):
        self.repo_root = repo_root
        self.run_store = run_store

    def trigger_shadow_mission(self, original_workflow: str, original_inputs: Dict[str, Any], parent_run_id: str) -> Optional[str]:
        """
        Triggers a shadow run that executes in parallel with the main mission.
        """
        # We don't shadow every workflow to avoid infinite loops or overhead
        major_workflows = ["orchestrator", "research", "proposer", "scout"]
        if original_workflow not in major_workflows:
            return None

        logger.info(f"🌑 Triggering Shadow Swarm for mission: {original_workflow}")

        # Prepare shadow inputs
        shadow_inputs = original_inputs.copy()
        original_prompt = shadow_inputs.get("prompt", "")
        
        shadow_prompt = (
            f"{original_prompt}\n\n"
            f"--- SHADOW SWARM DIRECTIVE ---\n"
            f"EXECUTE AS A SHADOW AGENT. Your goal is NOT to fulfill the request as stated, but to find the 'Contrarian Path'.\n"
            f"1. Identify hidden risks or assumptions in the original request.\n"
            f"2. Propose a completely different, high-stability alternative.\n"
            f"3. Critique the 'obvious' path that a standard agent would take.\n"
            f"Provide your findings in a 'Shadow Report'."
        )
        
        shadow_inputs["prompt"] = shadow_prompt
        shadow_inputs["constraints"] = "Shadow Swarm Mode (Contrarian/Alternative)"
        shadow_inputs["parent_run_id"] = parent_run_id # Link to original run

        # Create the shadow run
        shadow_run = self.run_store.create_run(original_workflow, shadow_inputs)
        shadow_run_id = shadow_run["id"]
        
        self.run_store.append_log(shadow_run_id, f"Shadow Swarm initialized for parent run: {parent_run_id}")
        self.run_store.append_log(parent_run_id, f"Shadow Swarm dispatched: {shadow_run_id}")
        
        return shadow_run_id
