# agents/cameron/__init__.py

from .prompt import get_system_prompt, get_full_prompt
from .behavior import get_behavior
from .config import get_config, CameronConfig

__all__ = ["get_system_prompt", "get_full_prompt", "get_behavior", "get_config", "CameronConfig", "initialize"]

def initialize() -> str:
    """Convenience function to initialize Cameron"""
    config = get_config()
    print(f"✅ Cameron Initialized | Model: {config.get_model()} | Swarm: {config.enable_shadow_swarm}")
    return get_full_prompt()
    