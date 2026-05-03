from abc import ABC, abstractmethod
from enum import Enum


class IncidentStatus(str, Enum):
    OPEN = 'OPEN'
    INVESTIGATING = 'INVESTIGATING'
    RESOLVED = 'RESOLVED'
    CLOSED = 'CLOSED'


class State(ABC):

    @abstractmethod
    def next_status(self) -> str:
        pass

    @abstractmethod
    def validate(self, rca: dict | None) -> None:
        pass


class OpenState(State):

    def next_status(self):
        return IncidentStatus.INVESTIGATING

    def validate(self, rca):
        pass


class InvestigatingState(State):

    def next_status(self):
        return IncidentStatus.RESOLVED

    def validate(self, rca):
        pass


class ResolvedState(State):

    def next_status(self):
        return IncidentStatus.CLOSED

    def validate(self, rca):

        if not rca:
            raise ValueError(
                'RCA is missing. Cannot close incident.'
            )

        missing = [
            f for f in [
                'root_cause',
                'fix_applied',
                'prevention_steps',
                'root_cause_category'
            ]
            if not rca.get(f)
        ]

        if missing:
            raise ValueError(
                f'RCA incomplete. Missing: {missing}'
            )


class ClosedState(State):

    def next_status(self):
        raise ValueError(
            'Incident is already CLOSED.'
        )

    def validate(self, rca):
        raise ValueError(
            'Incident is already CLOSED.'
        )


class WorkItemStateMachine:

    _states = {
        IncidentStatus.OPEN:
            OpenState(),

        IncidentStatus.INVESTIGATING:
            InvestigatingState(),

        IncidentStatus.RESOLVED:
            ResolvedState(),

        IncidentStatus.CLOSED:
            ClosedState(),
    }

    @classmethod
    def transition(
        cls,
        current_status: str,
        rca=None
    ) -> str:

        state = cls._states[
            IncidentStatus(current_status)
        ]

        state.validate(rca)

        return state.next_status().value
