import pytest

from app.workflow.state_machine import (
    WorkItemStateMachine
)


def test_cannot_close_without_rca():

    with pytest.raises(
        ValueError,
        match='RCA is missing'
    ):

        WorkItemStateMachine.transition(
            'RESOLVED',
            rca=None
        )


def test_cannot_close_with_incomplete_rca():

    with pytest.raises(
        ValueError,
        match='RCA incomplete'
    ):

        WorkItemStateMachine.transition(
            'RESOLVED',
            rca={
                'root_cause': 'x'
            }
        )


def test_can_close_with_complete_rca():

    rca = {
        'root_cause': 'DB OOM',

        'fix_applied': 'Restarted',

        'prevention_steps': 'Add limits',

        'root_cause_category':
            'Capacity Issue'
    }

    assert (
        WorkItemStateMachine.transition(
            'RESOLVED',
            rca=rca
        )
        == 'CLOSED'
    )


def test_open_to_investigating():

    assert (
        WorkItemStateMachine.transition(
            'OPEN'
        )
        == 'INVESTIGATING'
    )


def test_cannot_transition_from_closed():

    with pytest.raises(
        ValueError,
        match='already CLOSED'
    ):

        WorkItemStateMachine.transition(
            'CLOSED'
        )
