from __future__ import annotations

import asyncio
from typing import Any

from app.config import settings

try:  # pragma: no cover - optional dependency scaffold
    from temporalio.client import Client
except ImportError:  # pragma: no cover - optional dependency scaffold
    Client = Any  # type: ignore[assignment]


class TemporalUnavailableError(RuntimeError):
    pass


def temporal_ready() -> bool:
    return bool(settings.TEMPORAL_ENABLED)


async def connect_client() -> Client:
    if not temporal_ready():
        raise TemporalUnavailableError("Temporal is disabled in configuration")

    try:
        return await Client.connect(settings.TEMPORAL_HOST, namespace=settings.TEMPORAL_NAMESPACE)
    except ImportError as exc:  # pragma: no cover - optional dependency scaffold
        raise TemporalUnavailableError("Temporal SDK is not installed") from exc


async def start_workflow(workflow: Any, payload: dict, *, workflow_id: str) -> dict:
    client = await connect_client()
    handle = await client.start_workflow(
        workflow,
        payload,
        id=workflow_id,
        task_queue=settings.TEMPORAL_TASK_QUEUE,
    )
    return {"workflow_id": handle.id, "run_id": handle.run_id, "status": "started"}


async def signal_workflow(workflow_id: str, signal_name: str, payload: dict) -> dict:
    client = await connect_client()
    handle = client.get_workflow_handle(workflow_id)
    await handle.signal(signal_name, payload)
    return {"workflow_id": workflow_id, "signal": signal_name, "status": "signaled"}


def signal_workflow_sync(workflow_id: str, signal_name: str, payload: dict) -> dict:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(signal_workflow(workflow_id, signal_name, payload))
    raise TemporalUnavailableError("Cannot signal Temporal synchronously inside a running event loop")
