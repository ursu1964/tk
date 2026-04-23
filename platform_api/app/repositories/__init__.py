from __future__ import annotations

from importlib import import_module

__all__ = [
    "AnalyticsRepository",
    "ApplicationRepository",
    "LinkRepository",
    "EventRepository",
    "IncidentRepository",
    "ReportGovernanceRepository",
    "ReportControlRepository",
    "ReportDeliveryRepository",
    "ReportOutboundRepository",
    "ReportMetricsRepository",
    "RuntimeRepository",
    "AutonomyRepository",
    "AutonomyMlRepository",
    "MlopsRepository",
    "ReportSnapshotRepository",
    "ReportRepository",
    "ServerRepository",
]

_EXPORTS = {name: f"app.repositories.{name[:-10].lower()}_repository" for name in __all__}
_EXPORTS.update(
    {
        "LinkRepository": "app.repositories.link_repository",
        "EventRepository": "app.repositories.event_repository",
        "IncidentRepository": "app.repositories.incident_repository",
        "RuntimeRepository": "app.repositories.runtime_repository",
        "ReportRepository": "app.repositories.report_repository",
        "ServerRepository": "app.repositories.server_repository",
        "ReportSnapshotRepository": "app.repositories.report_snapshot_repository",
        "ReportGovernanceRepository": "app.repositories.report_governance_repository",
        "ReportControlRepository": "app.repositories.report_control_repository",
        "ReportDeliveryRepository": "app.repositories.report_delivery_repository",
        "ReportOutboundRepository": "app.repositories.report_outbound_repository",
        "ReportMetricsRepository": "app.repositories.report_metrics_repository",
        "AutonomyRepository": "app.repositories.autonomy_repository",
        "AutonomyMlRepository": "app.repositories.autonomy_ml_repository",
        "MlopsRepository": "app.repositories.mlops_repository",
        "ApplicationRepository": "app.repositories.application_repository",
        "AnalyticsRepository": "app.repositories.analytics_repository",
    }
)


def __getattr__(name: str):
    if name not in _EXPORTS:
        raise AttributeError(name)
    module = import_module(_EXPORTS[name])
    value = getattr(module, name)
    globals()[name] = value
    return value
