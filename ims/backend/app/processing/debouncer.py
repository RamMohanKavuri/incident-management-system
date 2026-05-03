import asyncio
import time

from collections import defaultdict

from app.core.config import settings


class Debouncer:
    def __init__(self):
        self.window = settings.DEBOUNCE_WINDOW_SEC
        self.threshold = settings.DEBOUNCE_THRESHOLD

        self._state = defaultdict(
            lambda: {
                'count': 0,
                'first_seen': time.time(),
                'work_item_id': None
            }
        )

        self._lock = asyncio.Lock()

    async def process(self, signal) -> tuple[bool, str | None]:
        '''
        Returns:
            (True, None)
                -> create new WorkItem

            (False, work_item_id)
                -> link to existing WorkItem
        '''

        cid = signal['component_id']

        async with self._lock:

            entry = self._state[cid]
            now = time.time()

            # Reset debounce window
            if now - entry['first_seen'] > self.window:
                entry.update({
                    'count': 0,
                    'first_seen': now,
                    'work_item_id': None
                })

            entry['count'] += 1

            # First signal -> create WorkItem
            if entry['count'] == 1:
                return True, None

            # Duplicate signal -> reuse WorkItem
            return False, entry['work_item_id']

    async def register_work_item(
        self,
        component_id: str,
        work_item_id: str
    ):
        async with self._lock:
            self._state[component_id][
                'work_item_id'
            ] = work_item_id


debouncer = Debouncer()
