from typing import Set, Dict
from app.models.workflow import WorkflowState

class StateMachineError(Exception):
    pass

class WorkflowStateMachine:
    """Manages legal state transitions for incident triage workflows."""

    ALLOWED_TRANSITIONS: Dict[WorkflowState, Set[WorkflowState]] = {
        WorkflowState.RECEIVED: {WorkflowState.PARSING, WorkflowState.FAILED},
        WorkflowState.PARSING: {WorkflowState.ANALYSED, WorkflowState.RETRYING, WorkflowState.FAILED},
        WorkflowState.ANALYSED: {WorkflowState.CLASSIFIED, WorkflowState.RETRYING, WorkflowState.FAILED},
        WorkflowState.CLASSIFIED: {WorkflowState.PRIORITISED, WorkflowState.RETRYING, WorkflowState.FAILED},
        WorkflowState.PRIORITISED: {WorkflowState.REPORT_DRAFTED, WorkflowState.RETRYING, WorkflowState.FAILED},
        WorkflowState.REPORT_DRAFTED: {WorkflowState.AWAITING_ANALYST_REVIEW, WorkflowState.FAILED},
        WorkflowState.AWAITING_ANALYST_REVIEW: {WorkflowState.APPROVED, WorkflowState.REJECTED},
        WorkflowState.RETRYING: {WorkflowState.PARSING, WorkflowState.ANALYSED, WorkflowState.CLASSIFIED, WorkflowState.PRIORITISED, WorkflowState.REPORT_DRAFTED, WorkflowState.FAILED},
        WorkflowState.APPROVED: set(),
        WorkflowState.REJECTED: set(),
        WorkflowState.FAILED: {WorkflowState.RECEIVED, WorkflowState.RETRYING}  # Allow re-run
    }

    @classmethod
    def can_transition(cls, current: WorkflowState, next_state: WorkflowState) -> bool:
        allowed = cls.ALLOWED_TRANSITIONS.get(current, set())
        return next_state in allowed

    @classmethod
    def validate_transition(cls, current: WorkflowState, next_state: WorkflowState):
        if not cls.can_transition(current, next_state):
            raise StateMachineError(
                f"Invalid workflow transition from '{current.value}' to '{next_state.value}'."
            )
