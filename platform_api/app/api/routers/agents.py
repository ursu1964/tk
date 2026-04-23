from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models.simulation_run import SimulationRun
from app.agents.coordinator import Coordinator

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/event")
def handle_agent_event(payload: dict, db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    return coordinator.handle_event(payload)


@router.post("/run")
def run_agents(db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    return coordinator.run()


@router.post("/heartbeat")
def heartbeat_agents(db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    return coordinator.ping()


@router.post("/simulate/{run_id}")
def simulate_agents(run_id: uuid.UUID, db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    run = db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
    if run is None:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    return coordinator.simulate({"id": str(run.id), "history": run.history})


@router.get("/dashboard")
def get_agent_dashboard(db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    return coordinator.get_dashboard()


@router.get("/history")
def get_agent_history(limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)) -> dict:
    coordinator = Coordinator(db)
    dashboard = coordinator.get_dashboard()
    return {
        "messages": dashboard["messages"][:limit],
        "memory": dashboard["memory"][:limit],
        "pending_approvals": dashboard["pending_approvals"][:limit],
    }
