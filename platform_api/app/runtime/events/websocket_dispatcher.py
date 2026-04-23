from __future__ import annotations

import asyncio
import json
from typing import Any

from fastapi import WebSocket

_websocket_clients: set[WebSocket] = set()
_pending_payloads: list[dict[str, Any]] = []


def register_websocket(websocket: WebSocket) -> None:
    _websocket_clients.add(websocket)


def unregister_websocket(websocket: WebSocket) -> None:
    _websocket_clients.discard(websocket)


def _serialize(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, default=str)


async def _safe_send(websocket: WebSocket, payload: dict[str, Any]) -> None:
    try:
        await websocket.send_text(_serialize(payload))
    except Exception:
        unregister_websocket(websocket)


def broadcast_runtime_event(payload: dict[str, Any]) -> None:
    _pending_payloads.append(dict(payload))
    if not _websocket_clients:
        return
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    for websocket in list(_websocket_clients):
        loop.create_task(_safe_send(websocket, payload))


async def flush_pending_events(websocket: WebSocket) -> None:
    for payload in list(_pending_payloads):
        await _safe_send(websocket, payload)

