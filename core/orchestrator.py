# core/orchestrator.py
"""
Main Orchestrator - The central coordinator of the Cameron system.
This is the new "brain" that replaces old logic.
"""

from typing import Dict, Any, Optional
from agents.cameron import get_full_prompt, get_config
from core.critic import critic
from core.workflow import run_with_critique


class Orchestrator:
    def __init__(self):
        self.name = "Cameron Orchestrator"
        self.config = get_config()
    
    async def process(self, user_input: str) -> Dict[str, Any]:
        """Main entry point for processing user requests"""
        
        print(f"🚀 Cameron Orchestrator received: {user_input[:100]}...")
        
        # 1. Get Cameron's base prompt
        prompt = get_full_prompt(user_input)
        
        # 2. (Future) Call LLM here to get Cameron's initial plan/output
        # For now, we'll simulate until you connect your LLM caller
        cameron_output = f"[Cameron would generate response here for: {user_input}]"
        
        # 3. Always run critic on important outputs
        critique_result = await run_with_critique(
            cameron_output, 
            stage="final_output", 
            high_stakes=True
        )
        
        return {
            "success": True,
            "input": user_input,
            "cameron_raw_output": cameron_output,
            "critique": critique_result,
            "final_decision": "approved" if critique_result.get("approved", False) else "needs_revision"
        }


# Global instance
orchestrator = Orchestrator()
