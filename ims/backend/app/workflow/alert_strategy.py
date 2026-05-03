from abc import ABC, abstractmethod


SEVERITY_MAP = {
    'RDBMS': 'P0',
    'API': 'P1',
    'MCP': 'P1',
    'CACHE': 'P2',
    'QUEUE': 'P2',
    'NOSQL': 'P2',
}


class AlertStrategy(ABC):

    @abstractmethod
    def alert(self, work_item: dict):
        pass


class P0CriticalAlert(AlertStrategy):

    def alert(self, wi):
        print(
            f'[P0 CRITICAL] '
            f'PagerDuty -> '
            f'{wi["component_id"]} | {wi["id"]}'
        )

        # TODO:
        # plug in PagerDuty SDK


class P1HighAlert(AlertStrategy):

    def alert(self, wi):
        print(
            f'[P1 HIGH] '
            f'Slack alert -> '
            f'{wi["component_id"]} | {wi["id"]}'
        )

        # TODO:
        # plug in Slack webhook


class P2MediumAlert(AlertStrategy):

    def alert(self, wi):
        print(
            f'[P2 MEDIUM] '
            f'Email -> '
            f'{wi["component_id"]} | {wi["id"]}'
        )

        # TODO:
        # plug in SMTP / SendGrid


class AlertContext:

    _strategies = {
        'RDBMS': P0CriticalAlert(),
        'API': P1HighAlert(),
        'MCP': P1HighAlert(),
        'CACHE': P2MediumAlert(),
        'QUEUE': P2MediumAlert(),
        'NOSQL': P2MediumAlert(),
    }

    @classmethod
    def alert(
        cls,
        component_type: str,
        work_item: dict
    ):

        cls._strategies.get(
            component_type,
            P2MediumAlert()
        ).alert(work_item)
