import json
import re
import logging
from pathlib import Path
from typing import Any, List, Dict
from datetime import datetime

class StateOrchestrator:
    """
    Advanced agentic orchestration using a Blackboard pattern.
    Allows agents to read and write shared state across multiple turns.
    Part of 'Project Agentic Pivot' Phase 1.
    """
    def __init__(self, repo_root: Path, run_store: Any, ollama: Any, run_id: str):
        self.repo_root = repo_root
        self.run_store = run_store
        self.ollama = ollama
        self.run_id = run_id
        self.logger = logging.getLogger(f"StateOrchestrator-{run_id}")

    def get_blackboard(self) -> Dict[str, Any]:
        """Retrieve current shared state."""
        return self.run_store.get_blackboard(self.run_id)

    def update_blackboard(self, updates: Dict[str, Any]):
        """Update shared state and log the change."""
        self.run_store.update_blackboard(self.run_id, updates)
        self.run_store.append_log(self.run_id, f"Blackboard updated keys: {list(updates.keys())}")

    async def execute_turn(self, agent_id: str, task_description: str, context_keys: List[str] = None) -> str:
        """
        Execute a single agent turn with access to specific blackboard context.
        """
        # Delay import to avoid circular dependency
        from server.flexible_workflows import _load_agent_instruction
        
        self.run_store.append_log(self.run_id, f"--- Agent Turn: {agent_id} ---")
        self.run_store.append_log(self.run_id, f"Task: {task_description}")
        
        # Load instructions
        try:
            instruction = _load_agent_instruction(self.repo_root, agent_id)
        except Exception as e:
            self.run_store.append_log(self.run_id, f"Error loading agent {agent_id}: {e}")
            raise

        # Gather context
        blackboard = self.get_blackboard()
        context = {}
        if context_keys:
            for key in context_keys:
                context[key] = blackboard.get(key)
        else:
            context = blackboard # Default to full context

        # Construct the prompt
        prompt = f"""
### MISSION CONTEXT (BLACKBOARD)
{json.dumps(context, indent=2)}

### CURRENT TASK
{task_description}

### OPERATIONAL DIRECTIVES
1. Analyze the context and perform the task.
2. To share data with subsequent agents, include a JSON block in your response:
   UPDATE_BLACKBOARD: {{"key": "value"}}
3. Be precise and technical. Avoid conversational filler.
"""

        # Generate response
        response = self.ollama.generate(instruction, prompt, temperature=0.3)
        
        # Extract blackboard updates
        self._process_updates(response)
        
        return response

    def _process_updates(self, response: str):
        """Parses the agent response for UPDATE_BLACKBOARD blocks."""
        updates = {}
        # Look for UPDATE_BLACKBOARD: { ... }
        # We use re.DOTALL to catch multi-line JSON
        matches = re.findall(r'UPDATE_BLACKBOARD:\s*(\{.*?\})', response, re.DOTALL)
        
        for match in matches:
            try:
                # Clean up potential markdown formatting
                clean_json = re.sub(r'```json\s*|\s*```', '', match).strip()
                data = json.loads(clean_json)
                updates.update(data)
            except json.JSONDecodeError as e:
                self.run_store.append_log(self.run_id, f"Warning: Failed to parse blackboard update: {e}")

        if updates:
            self.update_blackboard(updates)

    async def run_sequence(self, sequence: List[Dict[str, Any]]) -> str:
        """
        Runs a predefined sequence of agent turns with support for HOTL checkpoints.
        """
        self.run_store.append_log(self.run_id, "🚀 Processing State-Aware Sequence")
        
        # Check if we are resuming
        blackboard = self.get_blackboard()
        start_index = blackboard.get("resume_at_index", 0)
        
        if start_index > 0:
            self.run_store.append_log(self.run_id, f"🔄 Resuming sequence from step {start_index}")
        
        # We need to maintain the existing final_responses if we are resuming
        # But for now, let's just append to the log and the final report will be generated at the end
        final_responses = [] # TODO: Persist partial responses if needed
        
        for idx, step in enumerate(sequence):
            if idx < start_index:
                continue
            
            # Handle Checkpoints
            if step.get("type") == "checkpoint":
                self.run_store.update_run(self.run_id, status="pending_approval")
                self.update_blackboard({
                    "resume_at_index": idx + 1,
                    "approval_reason": step.get("reason", "Human-on-the-loop checkpoint"),
                    "checkpoint_reached": datetime.now().isoformat()
                })
                self.run_store.append_log(self.run_id, f"🛑 HOTL Checkpoint reached: {step.get('reason')}. Waiting for human approval.")
                return "PAUSED_FOR_APPROVAL"

            agent = step["agent"]
            task = step["task"]
            keys = step.get("context")
            
            response = await self.execute_turn(agent, task, keys)
            final_responses.append(f"## {agent.capitalize()} Output (Step {idx})\n\n{response}")
            
        # Clear resume index on completion
        self.update_blackboard({"resume_at_index": 0, "approval_reason": None})
        
        return "\n\n---\n\n".join(final_responses)
