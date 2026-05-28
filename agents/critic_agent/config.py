# agents/critic_agent/config.py
from dataclasses import dataclass

@dataclass
class CriticConfig:
    # Model settings
    default_model: str = "gemma4:31b-cloud"
    temperature: float = 0.2          # Low temperature = more consistent & harsh
    max_tokens: int = 4096
    
    # Criticism style
    strictness: float = 0.85          # 0.0 = gentle, 1.0 = extremely ruthless
    focus_silent_failures: bool = True
    focus_risks: bool = True
    focus_efficiency: bool = True
    focus_reasoning: bool = True
    
    # Behavior
    high_stakes_multiplier: float = 1.4   # Become stricter on important tasks

def get_config() -> CriticConfig:
    return CriticConfig()
