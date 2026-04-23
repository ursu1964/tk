from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import agent_actions
from app.api.routers import agents
from app.api.routers import alert_flow
from app.api.routers import analytics
from app.api.routers import analysis
from app.api.routers import applications
from app.api.routers import autonomy
from app.api.routers import cognitive
from app.api.routers import control
from app.api.routers import correlations
from app.api.routers import decisions
from app.api.routers import digital_twin
from app.api.routers import events
from app.api.routers import evolution
from app.api.routers import gnn
from app.api.routers import health
from app.api.routers import imports
from app.api.routers import incidents
from app.api.routers import marl
from app.api.routers import master_data_imports
from app.api.routers import metrics
from app.api.routers import ml
from app.api.routers import mlops
from app.api.routers import modules
from app.api.routers import reports
from app.api.routers import rl
from app.api.routers import runtime_events
from app.api.routers import servers
from app.api.routers import simulation
from app.api.routers import tenants
from app.api.routers import topology
from app.api.routers import webhooks
from app.core.config import settings
from app.middleware.request_trace import RequestTraceMiddleware

app = FastAPI(title="Ticket Analytics Platform", version="0.1.0")

app.add_middleware(RequestTraceMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(incidents.router)
app.include_router(imports.router)
app.include_router(master_data_imports.router)
app.include_router(servers.router)
app.include_router(applications.router)
app.include_router(analytics.router)
app.include_router(autonomy.router)
app.include_router(agents.router)
app.include_router(evolution.router)
app.include_router(digital_twin.router)
app.include_router(events.router)
app.include_router(metrics.router)
app.include_router(marl.router)
app.include_router(modules.router)
app.include_router(mlops.router)
app.include_router(ml.router)
app.include_router(topology.router)
app.include_router(simulation.router)
app.include_router(tenants.router)
app.include_router(reports.router)
app.include_router(webhooks.router)
app.include_router(analysis.router)
app.include_router(agent_actions.router)
app.include_router(alert_flow.router)
app.include_router(gnn.router)
app.include_router(cognitive.router)
app.include_router(rl.router)
app.include_router(runtime_events.router)
app.include_router(decisions.router)
app.include_router(control.router)
app.include_router(correlations.router)

if settings.TEMPORAL_ENABLED:
    from app.api.routers import orchestration

    app.include_router(orchestration.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "ok"}
