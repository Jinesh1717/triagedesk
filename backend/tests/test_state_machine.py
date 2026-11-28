import pytest
from app.models.workflow import WorkflowState
from app.orchestrator.state_machine import WorkflowStateMachine, StateMachineError

def test_legal_state_machine_transitions():
    assert WorkflowStateMachine.can_transition(WorkflowState.RECEIVED, WorkflowState.PARSING)
    assert WorkflowStateMachine.can_transition(WorkflowState.PARSING, WorkflowState.ANALYSED)
    assert WorkflowStateMachine.can_transition(WorkflowState.ANALYSED, WorkflowState.CLASSIFIED)
    assert WorkflowStateMachine.can_transition(WorkflowState.CLASSIFIED, WorkflowState.PRIORITISED)
    assert WorkflowStateMachine.can_transition(WorkflowState.PRIORITISED, WorkflowState.REPORT_DRAFTED)
    assert WorkflowStateMachine.can_transition(WorkflowState.REPORT_DRAFTED, WorkflowState.AWAITING_ANALYST_REVIEW)
    assert WorkflowStateMachine.can_transition(WorkflowState.AWAITING_ANALYST_REVIEW, WorkflowState.APPROVED)
    assert WorkflowStateMachine.can_transition(WorkflowState.AWAITING_ANALYST_REVIEW, WorkflowState.REJECTED)

def test_illegal_state_machine_transition():
    # Cannot jump straight from RECEIVED to APPROVED
    assert not WorkflowStateMachine.can_transition(WorkflowState.RECEIVED, WorkflowState.APPROVED)
    with pytest.raises(StateMachineError):
        WorkflowStateMachine.validate_transition(WorkflowState.RECEIVED, WorkflowState.APPROVED)

    # Cannot transition out of APPROVED
    assert not WorkflowStateMachine.can_transition(WorkflowState.APPROVED, WorkflowState.PARSING)
    with pytest.raises(StateMachineError):
        WorkflowStateMachine.validate_transition(WorkflowState.APPROVED, WorkflowState.PARSING)
