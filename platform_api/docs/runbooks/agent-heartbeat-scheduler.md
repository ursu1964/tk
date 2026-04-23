# Agent Heartbeat Scheduler

Purpose:
- keep the agent coordination dashboard current even when no coordination event is triggered

How to run:
- `uv run python -m app.runtime.agent_heartbeat_scheduler`

Behavior:
- refreshes the agent heartbeats on a fixed interval
- uses the same coordinator and heartbeat store as the manual refresh path
- keeps active / idle / offline status aligned with persisted health data

Operational notes:
- disable with `AGENT_HEARTBEAT_ENABLED=false`
- tune with `AGENT_HEARTBEAT_INTERVAL_SECONDS=300`
- the scheduler is lightweight and safe to run alongside the rest of the platform
