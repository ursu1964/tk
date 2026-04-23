from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.runtime.events.websocket_dispatcher import flush_pending_events, register_websocket, unregister_websocket

router = APIRouter(prefix="/runtime/events", tags=["runtime-events"])


@router.websocket("/ws")
async def runtime_events_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    register_websocket(websocket)
    try:
        await flush_pending_events(websocket)
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        unregister_websocket(websocket)
    finally:
        unregister_websocket(websocket)

