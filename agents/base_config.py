from dataclasses import dataclass
from typing import Optional

@dataclass
class AgentConfig:
    """Base configuration for all agents."""
    default_model: str = "gemma4:31b-cloud"
    temperature: float = 0.3
    max_tokens: int = 4096

    def get_model(self) -> str:
        return self.default_model
