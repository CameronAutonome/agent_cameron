# agents/developer/config.py
from dataclasses import dataclass
from agents.base_config import AgentConfig
from config.model_config import model_config

@dataclass
class DeveloperConfig(AgentConfig):
    temperature: float = 0.2
    max_tokens: int = 8192

    def get_model(self, use_frontier: bool = False) -> str:
        """Get model with fallback logic"""
        return model_config.get_model_for("developer", use_frontier)

def get_config() -> DeveloperConfig:
    return DeveloperConfig()
