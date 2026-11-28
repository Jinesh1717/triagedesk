from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class WorkflowState(str, Enum):
    RECEIVED = "RECEIVED"
    PARSING = "PARSING"
    ANALYSED = "ANALYSED"
    CLASSIFIED = "CLASSIFIED"
    PRIORITISED = "PRIORITISED"
    REPORT_DRAFTED = "REPORT_DRAFTED"
    AWAITING_ANALYST_REVIEW = "AWAITING_ANALYST_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    RETRYING = "RETRYING"
    FAILED = "FAILED"

class StepExecution(BaseModel):
    step_name: str
    agent_name: str
    state: str  # pending, in_progress, completed, failed, degraded
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error: Optional[str] = None
    retry_count: int = 0

class WorkflowRun(BaseModel):
    run_id: str
    incident_id: str
    current_state: WorkflowState
    created_at: str
    updated_at: str
    steps: List[StepExecution] = Field(default_factory=list)
    logs_count: int = 0
    error_message: Optional[str] = None
    is_degraded: bool = False
