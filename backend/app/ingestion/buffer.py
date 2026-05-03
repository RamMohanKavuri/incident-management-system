import asyncio

class BufferFullError(Exception):
    pass

class SignalBuffer:
    def __init__(self, maxsize: int = 50000):
        self._queue = asyncio.Queue(maxsize=maxsize)

    async def put(self, signal: dict) -> None:
        try:
            self._queue.put_nowait(signal)
        except asyncio.QueueFull:
            raise BufferFullError("Buffer full — signal dropped")

    async def get(self) -> dict:
        return await self._queue.get()

    def task_done(self): self._queue.task_done()
    def qsize(self): return self._queue.qsize()

signal_buffer = SignalBuffer()