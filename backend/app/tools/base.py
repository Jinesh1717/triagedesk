from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class ToolError(Exception):
    """Base exception for all tool failures."""
    pass

class ToolValidationError(ToolError):
    """Raised when tool input validation fails."""
    pass

class ToolExecutionError(ToolError):
    """Raised when tool execution fails."""
    pass

class FaultInjectionError(ToolExecutionError):
    """Simulated fault injected for testing retry and fallback mechanisms."""
    pass

class BaseTool(ABC):
    name: str = ""
    description: str = ""

    @abstractmethod
    def run(self, **kwargs) -> Any:
        """Executes the tool with validated arguments."""
        pass
