from __future__ import annotations

import argparse
import csv
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve()
PROJECT_ROOT = SCRIPT_PATH.parents[1]
VENV_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"

if VENV_PYTHON.exists() and Path(sys.executable).resolve() != VENV_PYTHON.resolve():
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), str(SCRIPT_PATH), *sys.argv[1:]])

sys.path.insert(0, str(PROJECT_ROOT))

import app.models as model_registry
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.application import Application  # noqa: F401  # ensure related mappers are registered
from app.models.event import Event  # noqa: F401
from app.models.event_incident_link import EventIncidentLink  # noqa: F401
from app.models.event_server_link import EventServerLink  # noqa: F401
from app.models.incident import Incident  # noqa: F401
from app.models.incident_application_link import IncidentApplicationLink  # noqa: F401
from app.models.incident_server_link import IncidentServerLink  # noqa: F401
from app.models.server import Server  # noqa: F401
from app.models.server_application_link import ServerApplicationLink  # noqa: F401
from app.ingestion.ingestion_service import IncidentIngestionService

for _model_name in model_registry.__all__:
    getattr(model_registry, _model_name)


HEADER = [
    "number",
    "category",
    "subcategory",
    "business_service",
    "service_offering",
    "cmdb_ci",
    "assignment_group",
    "assigned_to",
    "state",
    "incident_state",
    "active",
    "reopen_count",
    "impact",
    "urgency",
    "priority",
    "short_description",
    "description",
    "work_notes",
    "comments",
    "close_notes",
    "close_code",
    "opened_at",
    "resolved_at",
    "closed_at",
    "due_date",
    "sla_due",
    "business_duration",
    "calendar_duration",
    "parent_incident",
    "problem_id",
    "change_request",
    "caused_by",
    "related_records",
    "correlation_id",
    "correlation_display",
    "u_alert_id",
    "u_source_system",
    "sys_created_on",
    "sys_created_by",
    "sys_updated_on",
    "sys_updated_by",
]


def _iso(value: datetime | None) -> str:
    return "" if value is None else value.replace(microsecond=0).isoformat()


def _pick(seq: list[str], index: int) -> str:
    return seq[index % len(seq)]


def build_row(index: int, base_time: datetime) -> dict[str, str]:
    number = f"INC{9000001 + index:07d}"
    priority = (index % 5) + 1
    impact = min(3, 1 + (priority - 1) // 2)
    urgency = min(3, 1 + (priority - 1) // 2)

    categories = ["network", "software", "database", "hardware", "security", "request"]
    subcategories = ["latency", "bug", "failure", "capacity", "access", "maintenance"]
    services = ["payments", "orders", "identity", "catalog", "search", "platform"]
    offerings = ["payment-api", "orders-api", "auth-api", "catalog-api", "search-api", "platform-api"]
    servers = ["server-01", "server-02", "server-03"]
    groups = ["netops", "appops", "sre", "dbops", "security", "support"]
    assignees = ["jdoe", "asmith", "mjones", "bchen", "kpatel", "rgarcia"]
    states = ["New", "In Progress", "On Hold", "Resolved", "Closed"]
    incident_states = ["New", "In Progress", "On Hold", "Resolved", "Closed"]
    sources = ["monitoring", "observability", "service-now", "api-gateway"]

    opened_at = base_time + timedelta(minutes=index * 5)
    active = index % 3 != 0
    closed = index % 3 == 0

    if active:
        resolved_at = None
        closed_at = None
        state = _pick(states[:3], index)
        incident_state = _pick(incident_states[:3], index)
        close_notes = ""
        close_code = ""
    else:
        resolved_at = opened_at + timedelta(hours=2 + (index % 5))
        closed_at = resolved_at + timedelta(minutes=30)
        state = _pick(states[3:], index)
        incident_state = _pick(incident_states[3:], index)
        close_notes = "Auto-closed after remediation"
        close_code = "Resolved by assignment"

    sla_window_hours = {1: 4, 2: 8, 3: 12, 4: 24, 5: 48}[priority]
    sla_due = opened_at + timedelta(hours=sla_window_hours)
    due_date = opened_at + timedelta(hours=sla_window_hours + 2)

    if index % 17 == 0:
        correlation_id = "ABC123"
        cmdb_ci = "server-01"
        u_alert_id = "ALERT001"
        u_source_system = "monitoring"
        correlation_display = "Payment API outage"
    elif index % 29 == 0:
        correlation_id = "XYZ456"
        cmdb_ci = "server-02"
        u_alert_id = "ALERT002"
        u_source_system = "observability"
        correlation_display = "Orders API error"
    else:
        correlation_id = f"CORR{index:05d}"
        cmdb_ci = _pick(servers, index)
        u_alert_id = f"ALERT{1000 + index}"
        u_source_system = _pick(sources, index)
        correlation_display = f"{_pick(services, index).title()} incident {index + 1}"

    related_records = f"server:{cmdb_ci}; app:{_pick(services, index)}"
    business_duration = 0 if active else int((resolved_at - opened_at).total_seconds() // 60) if resolved_at else ""
    calendar_duration = 0 if active else int((closed_at - opened_at).total_seconds() // 60) if closed_at else ""

    return {
        "number": number,
        "category": _pick(categories, index),
        "subcategory": _pick(subcategories, index),
        "business_service": _pick(services, index),
        "service_offering": _pick(offerings, index),
        "cmdb_ci": cmdb_ci,
        "assignment_group": _pick(groups, index),
        "assigned_to": _pick(assignees, index),
        "state": state,
        "incident_state": incident_state,
        "active": "true" if active else "false",
        "reopen_count": str(index % 4),
        "impact": str(impact),
        "urgency": str(urgency),
        "priority": str(priority),
        "short_description": f"{_pick(services, index).title()} incident {index + 1}",
        "description": f"Generated incident {index + 1} for {_pick(services, index)} on {cmdb_ci}.",
        "work_notes": "",
        "comments": "",
        "close_notes": close_notes,
        "close_code": close_code,
        "opened_at": _iso(opened_at),
        "resolved_at": _iso(resolved_at),
        "closed_at": _iso(closed_at),
        "due_date": _iso(due_date),
        "sla_due": _iso(sla_due),
        "business_duration": str(business_duration),
        "calendar_duration": str(calendar_duration),
        "parent_incident": "",
        "problem_id": "",
        "change_request": "",
        "caused_by": "",
        "related_records": related_records,
        "correlation_id": correlation_id,
        "correlation_display": correlation_display,
        "u_alert_id": u_alert_id,
        "u_source_system": u_source_system,
        "sys_created_on": _iso(opened_at),
        "sys_created_by": "import_job",
        "sys_updated_on": _iso(opened_at),
        "sys_updated_by": "import_job",
    }


def generate_csv(path: Path, count: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    base_time = datetime(2026, 4, 20, 0, 0, tzinfo=timezone.utc)

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        for index in range(count):
            writer.writerow(build_row(index, base_time))

    return path


def import_csv(path: Path, database_url: str) -> dict:
    engine = create_engine(database_url, echo=False, pool_pre_ping=True)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)
    db = session_local()
    try:
        service = IncidentIngestionService(db)
        return service.import_from_csv(str(path))
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate and import synthetic incidents.")
    parser.add_argument("--count", type=int, default=6000)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("mock_data/generated/incidents_6000.csv"),
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--database-url",
        type=str,
        default="postgresql://postgres:cornel64@127.0.0.1:5432/ticket_db",
        help="SQLAlchemy database URL for the target Postgres database.",
    )
    args = parser.parse_args()

    random.seed(args.seed)
    csv_path = generate_csv(args.output, args.count)
    result = import_csv(csv_path, args.database_url)

    print(
        f"generated {args.count} incidents at {csv_path} "
        f"and imported {result['imported_rows']} rows "
        f"(skipped {result['skipped_rows']})"
    )


if __name__ == "__main__":
    main()
