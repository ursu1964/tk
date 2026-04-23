from __future__ import annotations

from app.events.catalog import EVENT_CATALOG, PRODUCTION_CORE_EVENT_CATALOG
from app.services.event_store_service import EventStoreService


def test_event_catalog_core_is_smaller_than_full_catalog():
    full_catalog = EventStoreService.catalog(scope="full")
    core_catalog = EventStoreService.catalog(scope="core")

    assert full_catalog == {category: list(values) for category, values in EVENT_CATALOG.items()}
    assert core_catalog == {category: list(values) for category, values in PRODUCTION_CORE_EVENT_CATALOG.items()}
    assert sum(len(values) for values in core_catalog.values()) < sum(len(values) for values in full_catalog.values())
