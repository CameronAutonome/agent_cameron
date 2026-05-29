from typing import Callable, Dict, Any
from pathlib import Path

class WorkflowRegistry:
    """
    Central registry for all system workflows.
    Decouples workflow execution from the API endpoint logic.
    """
    def __init__(self):
        self._registry: Dict[str, Callable] = {}

    def register(self, name: str, func: Callable):
        """Registers a workflow function."""
        self._registry[name] = func

    def get(self, name: str) -> Callable:
        """Retrieves a workflow function or raises KeyError."""
        return self._registry[name]

    def list_workflows(self) -> list[str]:
        """Returns all registered workflow names."""
        return list(self._registry.keys())

# Global registry instance
registry = WorkflowRegistry()

def register_workflow(name: str):
    """Decorator to register workflows easily."""
    def decorator(func):
        registry.register(name, func)
        return func
    return decorator
