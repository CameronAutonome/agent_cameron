# agents/critic_agent/__init__.py

from .prompt import get_system_prompt, get_full_prompt
from .behavior import get_behavior
from .config import get_config, CriticConfig

__all__ = [
    "get_system_prompt",
    "get_full_prompt",
    "get_behavior",
    "get_config",
    "CriticConfig"
]

def initialize():
    """Convenience function"""
    config = get_config()
    print(f"✅ Critic Agent Initialized | Strictness: {config.strictness:.2f}")
    