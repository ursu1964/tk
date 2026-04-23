from __future__ import annotations

from app.models.server_application_link import ServerApplicationLink
from app.repositories.base import BaseRepository


class ServerApplicationLinkRepository(BaseRepository[ServerApplicationLink]):
    """Repository scaffold for server-application links."""

    def list_for_server(self, server_id: str) -> list[ServerApplicationLink]:
        raise NotImplementedError
