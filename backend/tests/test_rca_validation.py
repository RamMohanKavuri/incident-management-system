import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.workflow.state_machine import WorkItemStateMachine

def test_cannot_close_without_rca():
    try:
        WorkItemStateMachine.transition("RESOLVED", rca=None)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "missing" in str(e).lower() or "rca" in str(e).lower()

def test_cannot_close_with_incomplete_rca():
    try:
        WorkItemStateMachine.transition("RESOLVED", rca={"root_cause": "x"})
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "incomplete" in str(e).lower() or "missing" in str(e).lower()

def test_can_close_with_complete_rca():
    rca = {
        "root_cause": "DB OOM",
        "fix_applied": "Restarted with higher heap",
        "prevention_steps": "Add memory limits",
        "root_cause_category": "Capacity Issue"
    }
    result = WorkItemStateMachine.transition("RESOLVED", rca=rca)
    assert result == "CLOSED"

def test_open_to_investigating():
    result = WorkItemStateMachine.transition("OPEN")
    assert result == "INVESTIGATING"

def test_cannot_transition_from_closed():
    try:
        WorkItemStateMachine.transition("CLOSED")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "closed" in str(e).lower()
