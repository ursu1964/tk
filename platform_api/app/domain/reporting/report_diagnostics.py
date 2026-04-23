from __future__ import annotations


def build_report_diagnostics(*, report: dict) -> dict:
    items: list[str] = []

    analytics = report.get("analytics_summary", {})
    forecast = report.get("forecast_summary", {})
    executive = report.get("executive_summary", {})

    if analytics.get("total_incidents", 0) < 5:
        items.append("Selected window has low incident volume; forecast confidence may be limited.")

    if analytics.get("wave_count", 0) == 0:
        items.append("No incident waves detected in the selected window.")

    if analytics.get("p1_count", 0) == 0 and analytics.get("p2_count", 0) == 0:
        items.append("High-priority signal is sparse; risk interpretation is driven mostly by volume and trend.")

    if forecast.get("predicted_breaches", 0) == 0:
        items.append("Breach forecast is currently low; watch for under-sensitivity if SLA fields are sparse.")

    if executive.get("top_hotspot_server") is None:
        items.append("No top hotspot server identified; infrastructure hotspot ranking may be incomplete.")

    if not items:
        return {
            "level": "healthy",
            "items": ["No major reporting diagnostics detected."],
        }

    return {
        "level": "watch",
        "items": items,
    }
