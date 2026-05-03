import asyncio


class BufferFullError(Exception):
    pass


class SignalBuffer:
    '''
    Decouples fast ingestion from slow DB writes.
    put_nowait() NEVER blocks — drops signal if full instead of crashing.
    '''

    def __init__(self, maxsize: int = 50_000):
        self._queue = asyncio.Queue(maxsize=maxsize)

    async def put(self, signal: dict) -> None:
        try:
            self._queue.put_nowait(signal)   # non-blocking
        except asyncio.QueueFull:
            raise BufferFullError(
                'Buffer full — signal dropped'
            )

    async def get(self) -> dict:
        return await self._queue.get()

    def task_done(self):
        self._queue.task_done()

    def qsize(self):
        return self._queue.qsize()


# Singleton
signal_buffer = SignalBuffer()
