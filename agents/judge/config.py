# agents/judge/config.py
from dataclasses import dataclass
from agents.base_config import AgentConfig

@dataclass
class JudgeConfig(AgentConfig):
    # Model settings override
    temperature: float = 0.25          # Low temperature for consistent judgment
    max_tokens: int = 4096

    # Judging style
    strictness: float = 0.8
    emphasize_semantic_quality: bool = True
    emphasize_constraint_adherence: bool = True
    require_evidence_based_decision: bool = True

    # Swarm settings
    min_swarm_size: int = 2
    max_swarm_size: int = 5

def get_config() -> JudgeConfig:
    return JudgeConfig()
