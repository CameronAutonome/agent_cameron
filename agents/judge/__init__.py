# agents/judge/__init__.py

from .prompt import get_system_prompt, get_full_prompt
from .behavior import get_behavior
from .config import get_config, JudgeConfig

__all__ = [
    "get_system_prompt",
    "get_full_prompt",
    "get_behavior",
    "get_config",
    "JudgeConfig"
]

def initialize():
    config = get_config()
    print(f"✅ Judge Agent Initialized | Strictness: {config.strictness:.2f}")
    