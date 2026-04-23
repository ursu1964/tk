from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


EventStatus = Literal["pending", "running", "success", "failed"]


COMMAND_EVENTS = (
    "Command.Analysis.Run.Requested",
    "Command.Analysis.Cancel.Requested",
    "Command.Scenario.Create.Requested",
    "Command.Scenario.Update.Requested",
    "Command.Scenario.Delete.Requested",
    "Command.Incident.Analyze.Requested",
    "Command.Incident.Correlate.Requested",
    "Command.Forecast.Run.Requested",
    "Command.Report.Generate.Requested",
    "Command.Advisory.Generate.Requested",
    "Command.Advisory.Apply.Requested",
    "Command.Workspace.Create.Requested",
    "Command.Workspace.Switch.Requested",
)

JOB_LIFECYCLE_EVENTS = (
    "Analysis.Job.Created",
    "Analysis.Job.Queued",
    "Analysis.Job.Partitioned",
    "Analysis.Job.Started",
    "Analysis.Job.Running",
    "Analysis.Job.Completed.Success",
    "Analysis.Job.Completed.Failed",
    "Analysis.Job.Retrying",
    "Analysis.Job.Cancelled",
    "Analysis.Job.Timeout",
)

WORKER_EVENTS = (
    "Worker.Assigned",
    "Worker.Started",
    "Worker.Lock.Acquired",
    "Worker.Lock.Failed",
    "Worker.Execution.Started",
    "Worker.Execution.Completed",
    "Worker.Execution.Failed",
    "Worker.Execution.Retrying",
    "Worker.Execution.Timeout",
    "Worker.Released",
)

INCIDENT_TOPOLOGY_EVENTS = (
    "Incident.Created",
    "Incident.Updated",
    "Incident.Closed",
    "Incident.Reopened",
    "Incident.Priority.Calculated",
    "Incident.SLA.Breached",
    "Incident.SLA.Warning",
    "Incident.Correlation.Detected",
    "Incident.Correlation.Updated",
    "Incident.Linked.Server",
    "Incident.Linked.Application",
    "Incident.Linked.Event",
    "Topology.Server.Linked",
    "Topology.Application.Linked",
    "Topology.Dependency.Detected",
    "Topology.Dependency.Updated",
    "Event.Ingested",
    "Event.Linked.Incident",
    "Event.Correlation.Detected",
)

ANALYTICS_ML_EVENTS = (
    "Analytics.Run.Started",
    "Analytics.Run.Completed",
    "Analytics.Run.Failed",
    "Analytics.Correlation.Calculated",
    "Analytics.Cluster.Detected",
    "Analytics.Pattern.Identified",
    "Analytics.RootCause.Detected",
    "Analytics.RootCause.Updated",
    "Analytics.Propagation.Calculated",
    "Analytics.Impact.Calculated",
    "Analytics.Anomaly.Detected",
    "Analytics.Anomaly.ScoreUpdated",
    "Analytics.Chaos.ScoreCalculated",
    "Analytics.Entropy.Calculated",
    "Analytics.Stability.Classified",
    "Analytics.Markov.TransitionCalculated",
    "Analytics.MCMC.SampleGenerated",
    "Analytics.Graph.Generated",
    "Analytics.Graph.Updated",
    "PredictiveInsightReady",
)

MARL_ADVISORY_EVENTS = (
    "MARL.Training.Started",
    "MARL.Training.Completed",
    "MARL.Training.Failed",
    "MARL.Shadow.RunStarted",
    "MARL.Shadow.Completed",
    "MARL.Shadow.Validated",
    "MARL.Policy.Generated",
    "MARL.Policy.Updated",
    "Advisory.Generated",
    "Advisory.Updated",
    "Advisory.Accepted",
    "Advisory.Rejected",
    "Advisory.Action.Proposed",
    "Advisory.Action.Executed",
    "Advisory.Action.Simulated",
    "DecisionReady",
)

FORECAST_EVENTS = (
    "Forecast.Run.Started",
    "Forecast.Run.Completed",
    "Forecast.Run.Failed",
    "Forecast.Risk.Calculated",
    "Forecast.Capacity.Estimated",
    "Forecast.Incident.Predicted",
    "Forecast.Trend.Detected",
    "Forecast.Trend.Updated",
)

REPORT_EVENTS = (
    "Report.Generate.Started",
    "Report.Generate.Completed",
    "Report.Generate.Failed",
    "Report.Export.PDF",
    "Report.Export.HTML",
    "Report.Export.Print",
    "Report.View.Preview",
)

UI_EVENTS = (
    "UI.Analysis.Updated",
    "UI.Analysis.Completed",
    "UI.Incident.Updated",
    "UI.Incident.DetailLoaded",
    "UI.Topology.Updated",
    "UI.Advisory.Ready",
    "UI.Advisory.Updated",
    "UI.Forecast.Ready",
    "UI.Forecast.Updated",
    "UI.Report.Ready",
    "UI.Error.Occurred",
)

AUDIT_SYSTEM_EVENTS = (
    "Audit.Event.Stored",
    "Audit.Job.Tracked",
    "Audit.Execution.Traced",
    "System.Started",
    "System.Shutdown",
    "System.Health.OK",
    "System.Health.Warning",
    "System.Health.Critical",
    "Queue.Job.Created",
    "Queue.Job.Assigned",
    "Queue.Job.Completed",
    "Queue.Job.Failed",
    "Partition.Assigned",
    "Partition.Rebalanced",
    "Lock.Acquired",
    "Lock.Released",
    "Lock.Timeout",
    "Scheduler.Job.Scheduled",
    "Scheduler.Job.Executed",
    "IncidentQueued",
    "AnalysisStarted",
    "AnalysisCompleted",
    "ControlActionPendingApproval",
    "ControlActionRejected",
    "ControlActionCompleted",
    "ControlActionRolledBack",
    "SimulationCompleted",
    "ChaosTestResult",
    "ReplayExecuted",
    "DecisionProposed",
    "ActionBlocked",
    "ActionPendingApproval",
    "ActionExecuted",
    "ActionFailed",
    "DecisionReady",
)

EVENT_CATALOG = {
    "command": COMMAND_EVENTS,
    "job_lifecycle": JOB_LIFECYCLE_EVENTS,
    "worker": WORKER_EVENTS,
    "incident_topology": INCIDENT_TOPOLOGY_EVENTS,
    "analytics_ml": ANALYTICS_ML_EVENTS,
    "marl_advisory": MARL_ADVISORY_EVENTS,
    "forecast": FORECAST_EVENTS,
    "report": REPORT_EVENTS,
    "ui": UI_EVENTS,
    "audit_system": AUDIT_SYSTEM_EVENTS,
}

PRODUCTION_CORE_EVENT_CATALOG = {
    "job_lifecycle": (
        "Analysis.Job.Created",
        "Analysis.Job.Queued",
        "Analysis.Job.Started",
        "Analysis.Job.Running",
        "Analysis.Job.Retrying",
        "Analysis.Job.Cancelled",
        "Analysis.Job.Timeout",
        "Analysis.Job.Completed.Success",
        "Analysis.Job.Completed.Failed",
    ),
    "worker": (
        "Worker.Started",
        "Worker.Execution.Started",
        "Worker.Execution.Completed",
        "Worker.Execution.Failed",
        "Worker.Released",
    ),
    "analytics_ml": (
        "Analytics.Run.Started",
        "Analytics.Run.Completed",
        "Analytics.Run.Failed",
        "Analytics.Chaos.ScoreCalculated",
        "Analytics.Entropy.Calculated",
        "Analytics.Stability.Classified",
        "PredictiveInsightReady",
    ),
    "marl_advisory": (
        "MARL.Training.Started",
        "MARL.Training.Completed",
        "MARL.Training.Failed",
        "MARL.Shadow.RunStarted",
        "MARL.Shadow.Completed",
        "MARL.Shadow.Validated",
        "Advisory.Generated",
        "Advisory.Accepted",
        "Advisory.Rejected",
        "Advisory.Action.Proposed",
        "Advisory.Action.Simulated",
        "DecisionReady",
    ),
    "ui": (
        "UI.Analysis.Completed",
    ),
    "audit_system": (
        "ControlActionPendingApproval",
        "ControlActionRejected",
        "ControlActionCompleted",
        "ControlActionRolledBack",
        "SimulationCompleted",
        "ChaosTestResult",
        "ReplayExecuted",
    ),
}

PRODUCTION_CORE_EVENT_TYPES = {event_type for values in PRODUCTION_CORE_EVENT_CATALOG.values() for event_type in values}

ALL_EVENT_TYPES = {event_type for values in EVENT_CATALOG.values() for event_type in values}


class EventAnchors(BaseModel):
    analysis_id: str | None = None
    job_id: str | None = None
    incident_id: str | None = None
    scenario_id: str | None = None
    workspace_id: str | None = None
    correlation_id: str | None = None


class EventEnvelope(BaseModel):
    event_id: UUID = Field(default_factory=uuid4)
    event_type: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    environment: str = "dev"
    anchors: EventAnchors = Field(default_factory=EventAnchors)
    status: EventStatus = "pending"
    metadata: dict[str, Any] = Field(default_factory=dict)
    data: dict[str, Any] = Field(default_factory=dict)


def normalize_event_type(event_type: str) -> str:
    return event_type.strip()


def is_known_event_type(event_type: str) -> bool:
    return normalize_event_type(event_type) in ALL_EVENT_TYPES


def is_production_core_event_type(event_type: str) -> bool:
    return normalize_event_type(event_type) in PRODUCTION_CORE_EVENT_TYPES


def validate_event_type(event_type: str) -> None:
    normalized = normalize_event_type(event_type)
    if normalized not in ALL_EVENT_TYPES:
        raise ValueError(f"Unsupported event_type={event_type}")
