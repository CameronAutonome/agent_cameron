# core/agent.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str):
        self.name = name
        self.config = None
    
    @abstractmethod
    async def run(self, task: str, **kwargs) -> Dict[str, Any]:
        pass
    
    async def critique_self(self, output: str):
        """Use internal critic"""
        from core.critic import critic
        return await critic.critique(output)
        