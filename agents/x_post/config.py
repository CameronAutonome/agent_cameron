from dataclasses import dataclass
from agents.base_config import AgentConfig

@dataclass
class XPostConfig(AgentConfig):
    temperature: float = 0.7
    max_tokens: int = 4096

def get_config() -> XPostConfig:
    return XPostConfig()
