# config/model_config.py
from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class ModelConfig:
    default_model: str = "gemma4:31b-cloud"
    frontier_model: str = "claude-4-opus"        # or grok-4, gpt-5, etc.
    fast_model: str = "gemma4:9b"                # for simple tasks
    fallback_model: str = "gemma4:31b-cloud"     # safety net

    # Per-role preferences
    role_preferences: Dict[str, str] = None

    def __post_init__(self):
        if self.role_preferences is None:
            self.role_preferences = {
                "cameron": "claude-4-opus",      # Main orchestrator gets best model
                "judge": "claude-4-opus",
                "critic": "claude-4-opus",
                "researcher": "gemma4:31b-cloud",
                "developer": "gemma4:31b-cloud",
                "x_post": "gemma4:31b-cloud",
                # ... add more
            }

    def get_model_for(self, agent_name: str, use_frontier: bool = False) -> str:
        if use_frontier:
            return self.frontier_model
        
        return self.role_preferences.get(agent_name.lower(), self.default_model)

# Global instance
model_config = ModelConfig()
