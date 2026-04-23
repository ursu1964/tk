from __future__ import annotations

import argparse
import sys
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import func, inspect, select, text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.ingestion.application_ingestion_service import ApplicationIngestionService
from app.ingestion.event_ingestion_service import EventIngestionService
from app.ingestion.ingestion_service import IncidentIngestionService
from app.ingestion.server_ingestion_service import ServerIngestionService
from app.models.application import Application
from app.models.event import Event
from app.models.incident import Incident
from app.models.server import Server
from app.repositories.event_repository import EventRepository
from app.services.correlation_linker_service import CorrelationLinkerService


def find_project_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "alembic.ini").exists():
            return parent
    return Path(__file__).resolve().parents[1]


ROOT = find_project_root()
DATA_ROOT = ROOT / "mock_data"
if not DATA_ROOT.exists():
    alt_data_root = ROOT.parent / "mock_data"
    DATA_ROOT = alt_data_root if alt_data_root.exists() else ROOT

DEFAULT_INCIDENTS = DATA_ROOT / "incidents.csv"
DEFAULT_SERVERS = DATA_ROOT / "servers.csv"
DEFAULT_APPLICATIONS = DATA_ROOT / "applications.csv"
DEFAULT_EVENTS = DATA_ROOT / "events.csv"
ALEMBIC_INI = ROOT / "alembic.ini"


def table_count(session, model) -> int:
    return int(session.execute(select(func.count()).select_from(model)).scalar_one())


def upgrade_database() -> None:
    try:
        config = Config(str(ALEMBIC_INI))
        command.upgrade(config, "head")
        print("schema: alembic upgrade completed")
    except Exception as exc:
        print(f"schema: alembic upgrade skipped ({exc.__class__.__name__}: {exc})")


def repair_incident_schema(db) -> bool:
    bind = db.get_bind()
    if bind is None:
        return False

    inspector = inspect(bind)
    if "incidents" not in inspector.get_table_names():
        return False

    repaired = False
    columns = {column["name"] for column in inspector.get_columns("incidents")}
    if "tenant_id" not in columns:
        db.execute(text("ALTER TABLE incidents ADD COLUMN tenant_id VARCHAR(100) NOT NULL DEFAULT 'default'"))
        repaired = True

    indexes = {index["name"] for index in inspector.get_indexes("incidents")}
    if "idx_incidents_tenant_id" not in indexes:
        db.execute(text("CREATE INDEX IF NOT EXISTS idx_incidents_tenant_id ON incidents (tenant_id)"))
        repaired = True

    unique_constraints = {constraint["name"] for constraint in inspector.get_unique_constraints("incidents")}
    if "uq_incidents_tenant_number" not in unique_constraints:
        if "uq_incidents_number" in unique_constraints:
            db.execute(text("ALTER TABLE incidents DROP CONSTRAINT uq_incidents_number"))
        db.execute(text("ALTER TABLE incidents ADD CONSTRAINT uq_incidents_tenant_number UNIQUE (tenant_id, number)"))
        repaired = True

    if repaired:
        db.commit()
        print("schema: repaired incidents tenant columns and constraints")
    return repaired


def maybe_import(label: str, file_path: Path, count: int, importer) -> bool:
    if count > 0:
        print(f"{label}: already present ({count} rows), skipping import")
        return False
    if not file_path.exists():
        print(f"{label}: source file not found at {file_path}, skipping")
        return False
    result = importer(str(file_path))
    print(f"{label}: imported {result['imported_rows']} rows from {file_path}")
    return result["imported_rows"] > 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap analysis data when the database is empty.")
    parser.add_argument("--incidents", type=Path, default=DEFAULT_INCIDENTS)
    parser.add_argument("--servers", type=Path, default=DEFAULT_SERVERS)
    parser.add_argument("--applications", type=Path, default=DEFAULT_APPLICATIONS)
    parser.add_argument("--events", type=Path, default=DEFAULT_EVENTS)
    parser.add_argument("--force-incidents", action="store_true", help="Import incidents even if rows already exist.")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        upgrade_database()
        repair_incident_schema(db)

        incident_count = table_count(db, Incident)
        server_count = table_count(db, Server)
        application_count = table_count(db, Application)
        event_count = table_count(db, Event)

        print(f"current rows -> incidents={incident_count}, servers={server_count}, applications={application_count}, events={event_count}")

        imported_any = False

        if incident_count == 0 or args.force_incidents:
            if args.incidents.exists():
                result = IncidentIngestionService(db).import_from_csv(str(args.incidents))
                print(f"incidents: imported {result['imported_rows']} rows from {args.incidents}")
                imported_any = imported_any or result["imported_rows"] > 0
            else:
                print(f"incidents: source file not found at {args.incidents}, skipping")
        else:
            print("incidents: already present, skipping import")

        if server_count == 0:
            imported_any = maybe_import("servers", args.servers, server_count, ServerIngestionService(db).import_from_csv) or imported_any
        else:
            print("servers: already present, skipping import")

        if application_count == 0:
            imported_any = maybe_import(
                "applications",
                args.applications,
                application_count,
                ApplicationIngestionService(db).import_from_csv,
            ) or imported_any
        else:
            print("applications: already present, skipping import")

        if event_count == 0:
            imported_any = maybe_import("events", args.events, event_count, EventIngestionService(db).import_from_csv) or imported_any
        else:
            print("events: already present, skipping import")

        if imported_any:
            linked = CorrelationLinkerService(db).link_events_to_incidents()
            print(
                "correlations: linked "
                f"{linked.get('linked', 0)} events to incidents "
                f"(skipped {linked.get('skipped', 0)})"
            )
        else:
            print("correlations: skipped, no new data imported")
    finally:
        db.close()


if __name__ == "__main__":
    main()
