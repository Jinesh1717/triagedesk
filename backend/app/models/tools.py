from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

class ToolInvocationLog(BaseModel):
    id: Optional[int] = None
    timestamp: str
    run_id: str
    agent: str
    tool: str
    input_payload: Dict[str, Any] = Field(..., description="Redacted / truncated input arguments")
    output_summary: Dict[str, Any] = Field(..., description="Structured summary of output")
    duration_ms: float
    status: str = "success"  # success, error, retry
    error_message: Optional[str] = None

class ToolResult(BaseModel):
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    retries_used: int = 0
    duration_ms: float = 0.0
