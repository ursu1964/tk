from __future__ import annotations

from app.domain.reporting.report_presenter import build_headline, highest_risk


def build_executive_summary(*, analytics: dict, forecast: dict) -> dict:
    hotspot_servers = analytics.get("hotspot_servers", [])
    hotspot_applications = analytics.get("hotspot_applications", [])
    growth_risk = forecast.get("growth_risk", {})
    breach_forecast = forecast.get("breach_forecast", {})
    staffing = forecast.get("staffing", {})

    predicted_breaches = float(breach_forecast.get("predicted_breaches", 0.0))
    recommended_staff = int(staffing.get("recommended_staff", 0))
    overall_risk = highest_risk(
        growth_risk.get("level", "low"),
        "critical" if predicted_breaches >= 6 else "high" if predicted_breaches >= 3 else "low",
    )

    top_hotspot_server = hotspot_servers[0]["hostname"] if hotspot_servers else None
    top_hotspot_application = hotspot_applications[0]["name"] if hotspot_applications else None

    headline = build_headline(
        overall_risk=overall_risk,
        predicted_breaches=predicted_breaches,
        top_hotspot_server=top_hotspot_server,
    )

    return {
        "overall_risk": overall_risk,
        "growth_risk": growth_risk.get("level", "low"),
        "predicted_breaches": predicted_breaches,
        "recommended_staff": recommended_staff,
        "top_hotspot_server": top_hotspot_server,
        "top_hotspot_application": top_hotspot_application,
        "headline": headline,
    }
