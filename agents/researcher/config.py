# agents/researcher/config.py
from dataclasses import dataclass
from config.model_config import model_config

@dataclass
class ResearcherConfig:
    temperature: float = 0.4
    max_tokens: int = 8192

    def get_model(self, use_frontier: bool = False) -> str:
        """Get model with fallback logic"""
        return model_config.get_model_for("researcher", use_frontier)

def get_config() -> ResearcherConfig:
    return ResearcherConfig()
