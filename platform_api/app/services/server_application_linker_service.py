from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingestion.normalizers.server_normalizer import normalize_server_record
from app.ingestion.parsers.server_csv_parser import parse_server_csv
from app.models.application import Application
from app.models.server import Server
from app.models.server_application_link import ServerApplicationLink
from app.repositories.link_repository import LinkRepository


class ServerApplicationLinkerService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.link_repo = LinkRepository(db)

    def link_from_csv(self, file_path: str) -> dict[str, int | str]:
        raw_records = parse_server_csv(file_path)
        records = [normalize_server_record(record) for record in raw_records]
        return self.link_from_server_records(records)

    def link_from_server_records(self, records: list[dict]) -> dict[str, int | str]:
        created_links = 0
        skipped_links = 0

        for record in records:
            hostname = record.get("hostname")
            application_names = record.get("application_names", [])

            if not hostname or not application_names:
                skipped_links += len(application_names) if application_names else 0
                continue

            server = self.db.execute(
                select(Server).where(Server.hostname == hostname)
            ).scalar_one_or_none()
            if server is None:
                skipped_links += len(application_names)
                continue

            for app_name in application_names:
                application = self.db.execute(
                    select(Application).where(Application.name == app_name)
                ).scalar_one_or_none()
                if application is None:
                    skipped_links += 1
                    continue

                if self.link_repo.has_server_application_link(server.id, application.id):
                    skipped_links += 1
                    continue

                self.db.add(
                    ServerApplicationLink(
                        server_id=server.id,
                        application_id=application.id,
                    )
                )
                created_links += 1

        self.db.commit()
        return {
            "status": "completed",
            "created_links": created_links,
            "skipped_links": skipped_links,
        }
