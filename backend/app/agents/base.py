from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.tools.registry import registry

class BaseAgent(ABC):
    name: str = "BaseAgent"
    role_description: str = ""

    def __init__(self):
        self.registry = registry

    @abstractmethod
    def run(self, context: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        """Runs the agent's task within the workflow run."""
        pass
