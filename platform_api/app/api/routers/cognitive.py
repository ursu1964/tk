from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.memory.retriever import build_memory_query_text, retrieve_similar_memories
from app.api.dependencies import get_db, get_tenant_id
from app.models.agent_memory import AgentMemory
from app.schemas.cognitive import CognitiveRunRead, CognitiveRunRequest
from app.services.cognitive_service import CognitiveService

router = APIRouter(prefix="/cognitive", tags=["cognitive"])


@router.post("/run", response_model=CognitiveRunRead)
def run_cognitive(
    payload: CognitiveRunRequest,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> CognitiveRunRead:
    service = CognitiveService(db, tenant_id=tenant_id)
    result = service.run(payload.model_dump())
    return CognitiveRunRead(
        run_id=str(result["memory"].get("id", result["incident_id"])),
        incident_id=result["incident_id"],
        status=result["status"],
        graph=result["graph"],
        gnn=result["gnn"],
        hybrid_reasoning=result["hybrid_reasoning"],
        plan=result["plan"],
        memory=result["memory"],
        retraining=result["retraining"],
    )


@router.get("/memory")
def list_cognitive_memory(db: Session = Depends(get_db), tenant_id: str = Depends(get_tenant_id)) -> dict:
    rows = (
        db.query(AgentMemory)
        .filter(AgentMemory.context_type == "cognitive_run")
        .order_by(AgentMemory.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "tenant_id": tenant_id,
        "items": [
            {
                "id": str(row.id),
                "context_type": row.context_type,
                "data": row.data,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ],
    }


@router.get("/memory/search")
def search_cognitive_memory(
    query: str = "",
    incident_id: str | None = None,
    limit: int = 5,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> dict:
    query_text = build_memory_query_text(query, incident_id)
    items = retrieve_similar_memories(
        db=db,
        query_text=query_text,
        incident_id=incident_id,
        limit=max(1, min(limit, 20)),
    )
    return {
        "tenant_id": tenant_id,
        "query": query,
        "incident_id": incident_id,
        "items": items,
    }
