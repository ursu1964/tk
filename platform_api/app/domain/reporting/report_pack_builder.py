from __future__ import annotations

from datetime import datetime, timezone

from app.domain.reporting.executive_summary import build_executive_summary
from app.domain.reporting.operational_brief import build_operational_brief


def build_report_pack(
    *,
    preset: str,
    start_at: str,
    end_at: str,
    analytics: dict,
    forecast: dict,
    learning: dict,
    print_mode: bool,
) -> dict:
    executive_summary = build_executive_summary(analytics=analytics, forecast=forecast)
    operational_brief = build_operational_brief(analytics=analytics, forecast=forecast)

    priority_distribution = analytics.get("priority_distribution", {})
    wave_count = len([wave for wave in analytics.get("incident_waves", []) if wave.get("is_wave")])

    analytics_summary = {
        "total_incidents": int(priority_distribution.get("total", 0)),
        "p1_count": int(priority_distribution.get("p1", 0)),
        "p2_count": int(priority_distribution.get("p2", 0)),
        "hotspot_server_count": len(analytics.get("hotspot_servers", [])),
        "hotspot_application_count": len(analytics.get("hotspot_applications", [])),
        "wave_count": wave_count,
    }

    forecast_summary = {
        "predicted_total_incidents": float(
            forecast.get("staffing", {}).get("predicted_total_incidents", 0.0)
        ),
        "predicted_breaches": float(forecast.get("breach_forecast", {}).get("predicted_breaches", 0.0)),
        "recommended_staff": int(forecast.get("staffing", {}).get("recommended_staff", 0)),
        "growth_risk": forecast.get("growth_risk", {}).get("level", "low"),
    }

    return {
        "title": "Incident Operations Forecast Pack",
        "window": {
            "preset": preset,
            "start_at": start_at,
            "end_at": end_at,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "executive_summary": executive_summary,
        "operational_brief": operational_brief,
        "analytics_summary": analytics_summary,
        "forecast_summary": forecast_summary,
        "learning_summary": learning,
        "recommended_actions": operational_brief["recommended_actions"],
        "print_mode": print_mode,
    }
