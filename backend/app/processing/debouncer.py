import asyncio
import time
from collections import defaultdict

class Debouncer:
    def __init__(self):
        self.window = 10
        self.threshold = 100
        self._state = defaultdict(
            lambda: {"count": 0, "first_seen": time.time(), "work_item_id": None}
        )
        self._lock = asyncio.Lock()

    async def process(self, signal: dict):
        cid = signal["component_id"]
        async with self._lock:
            entry = self._state[cid]
            now = time.time()
            if now - entry["first_seen"] > self.window:
                entry.update({"count": 0, "first_seen": now, "work_item_id": None})
            entry["count"] += 1
            if entry["count"] == 1:
                return True, None
            return False, entry["work_item_id"]

    async def register_work_item(self, component_id: str, work_item_id: str):
        async with self._lock:
            self._state[component_id]["work_item_id"] = work_item_id

debouncer = Debouncer()