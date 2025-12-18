from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine


class TaskQueue:
    def __init__(self) -> None:
        self._queue: asyncio.Queue = asyncio.Queue()

    async def enqueue(self, coro_factory: Callable[[], Coroutine[Any, Any, Any]]) -> None:
        await self._queue.put(coro_factory)

    async def worker(self) -> None:
        while True:
            coro_factory = await self._queue.get()
            try:
                await coro_factory()
            finally:
                self._queue.task_done()

    async def drain(self) -> None:
        await self._queue.join()
