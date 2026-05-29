# agents/cameron/config.py
from dataclasses import dataclass
from agents.base_config import AgentConfig

@dataclass
class CameronConfig(AgentConfig):
    # Model settings override
    temperature: float = 0.35
    max_tokens: int = 8192

    # Core capabilities
    enable_shadow_swarm: bool = True
    default_swarm_size: int = 3
    swarm_on_high_stakes_only: bool = True

    # Learning & Memory
    l1_penalty: float = 0.75
    l1_expiry_seconds: int = 3600
    l2_streak_threshold: int = 3

    # Quality control
    enable_semantic_validation: bool = True
    critic_threshold: float = 7.0
    always_critique_high_stakes: bool = True

# Global config instance
config = CameronConfig()

def get_config() -> CameronConfig:
    return config
