import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger("ShadowSwarm")

class ShadowSwarmEngine:
    """Orchestrates parallel 'Shadow' missions for contrarian analysis and alternative strategies."""
    
    def __init__(self, repo_root: Path, run_store: Any):
        self.repo_root = repo_root
        self.run_store = run_store

    def assess_complexity(self, prompt: str) -> bool:
        """Determines if a prompt is complex or high-stakes enough for a shadow run."""
        HIGH_STAKE_KEYWORDS = [
            "finance", "legal", "security", "deployment", "critical", 
            "structural", "permanent", "safety", "bella", "odin"
        ]
        
        # 1. Length Check (Proxy for complexity)
        if len(prompt) > 500:
            return True
            
        # 2. Keyword Check (High stakes)
        if any(kw in prompt.lower() for kw in HIGH_STAKE_KEYWORDS):
            return True
            
        return False

    def trigger_shadow_mission(self, original_workflow: str, original_inputs: Dict[str, Any], parent_run_id: str) -> Optional[str]:
        """
        Triggers a shadow run only for complex or high-stakes missions.
        Enforces a strict depth limit to prevent recursive shadow loops.
        """
        MAX_SHADOW_DEPTH = 1 # Only allow 1 level of shadow branching

        # 1. Workflow Limit
        major_workflows = ["orchestrator", "research", "proposer", "scout"]
        if original_workflow not in major_workflows:
            return None

        # 2. Depth Check (Loop Protection)
        try:
            parent_run = self.run_store.get_run(parent_run_id)
            current_depth = parent_run.get("depth", 0)
            if current_depth >= MAX_SHADOW_DEPTH:
                logger.info(f"🌑 Shadow Swarm suppressed: Max depth {MAX_SHADOW_DEPTH} reached.")
                return None
        except Exception as e:
            logger.error(f"Error verifying shadow depth: {e}")
            return None

        # 3. Strategic Limit (Complex/High-Stakes Only)
        prompt = original_inputs.get("prompt", "")
        if not self.assess_complexity(prompt):
            logger.info(f"⚪ Shadow Swarm skipped: Task is low-complexity.")
            return None

        logger.info(f"🌑 Strategic Shadow Swarm triggered: {original_workflow} (Depth: {current_depth + 1})")

        # Prepare shadow inputs
        shadow_inputs = original_inputs.copy()

        shadow_prompt = (
            f"{prompt}\n\n"
            f"--- SHADOW SWARM DIRECTIVE ---\n"
            f"EXECUTE AS A SHADOW AGENT. Your goal is NOT to fulfill the request as stated, but to find the 'Contrarian Path'.\n"
            f"1. Identify hidden risks or assumptions in the original request.\n"
            f"2. Propose a completely different, high-stability alternative.\n"
            f"3. Critique the 'obvious' path that a standard agent would take.\n"
            f"Provide your findings in a 'Shadow Report'."
        )

        shadow_inputs["prompt"] = shadow_prompt
        shadow_inputs["constraints"] = "Shadow Swarm Mode (Contrarian/Alternative)"
        shadow_inputs["parent_run_id"] = parent_run_id

        # Create the shadow run with incremented depth
        shadow_run = self.run_store.create_run(original_workflow, shadow_inputs)

        # Update the run store to include depth for the next potential generation
        self.run_store.update_run(shadow_run["id"], depth=current_depth + 1)

        return shadow_run["id"]
