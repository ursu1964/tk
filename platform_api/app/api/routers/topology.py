from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.services.topology_intelligence_service import TopologyIntelligenceService
from app.services.topology_service import TopologyService

router = APIRouter(prefix="/topology", tags=["topology"])


@router.get("/summary")
def get_topology_summary(db: Session = Depends(get_db)) -> dict:
    service = TopologyService(db)
    intelligence = TopologyIntelligenceService(db)
    summary = service.build_status()
    summary["topology_intelligence"] = intelligence.learn()
    return summary


@router.get("/nodes/{node_id}")
def get_topology_node(node_id: str, db: Session = Depends(get_db)) -> dict:
    service = TopologyService(db)
    detail = service.build_node_detail(node_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Topology node not found")
    return detail
