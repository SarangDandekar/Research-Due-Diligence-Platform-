"""In-memory pub/sub for live research progress streaming."""

from __future__ import annotations

import asyncio
from typing import Any


_listeners: dict[int, list[asyncio.Queue[dict[str, Any]]]] = {}
_lock = asyncio.Lock()


async def subscribe(session_id: int) -> asyncio.Queue[dict[str, Any]]:
    queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=64)
    async with _lock:
        _listeners.setdefault(session_id, []).append(queue)
    return queue


async def unsubscribe(session_id: int, queue: asyncio.Queue[dict[str, Any]]) -> None:
    async with _lock:
        listeners = _listeners.get(session_id, [])
        if queue in listeners:
            listeners.remove(queue)
        if not listeners and session_id in _listeners:
            del _listeners[session_id]


async def publish(session_id: int, payload: dict[str, Any]) -> None:
    async with _lock:
        listeners = list(_listeners.get(session_id, []))
    for queue in listeners:
        try:
            queue.put_nowait(payload)
        except asyncio.QueueFull:
            try:
                queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
            try:
                queue.put_nowait(payload)
            except asyncio.QueueFull:
                pass
