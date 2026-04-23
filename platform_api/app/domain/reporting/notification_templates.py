from __future__ import annotations


def render_template(*, template_code: str, snapshot_payload: dict) -> dict:
    title = snapshot_payload.get("title", "Report")
    summary = snapshot_payload.get("executive_summary", {})
    forecast = snapshot_payload.get("forecast_summary", {})

    context = {
        "title": title,
        "risk_level": summary.get("overall_risk", "unknown"),
        "headline": summary.get("headline", ""),
        "predicted_breaches": forecast.get("predicted_breaches", 0),
        "recommended_staff": forecast.get("recommended_staff", 0),
        "growth_risk": forecast.get("growth_risk", "unknown"),
        "predicted_total_incidents": forecast.get("predicted_total_incidents", 0),
    }

    if template_code == "executive_summary_email":
        return {
            "subject": f"[Report] {context['title']} - Risk {context['risk_level']}",
            "body_html": (
                f"<h1>{context['title']}</h1>"
                f"<p>{context['headline']}</p>"
                f"<p>Predicted breaches: {context['predicted_breaches']}</p>"
                f"<p>Recommended staff: {context['recommended_staff']}</p>"
            ),
        }

    if template_code == "ops_review_email":
        return {
            "subject": f"[Ops Review] {context['title']}",
            "body_html": (
                f"<h1>{context['title']}</h1>"
                f"<p>Growth risk: {context['growth_risk']}</p>"
                f"<p>Predicted incidents: {context['predicted_total_incidents']}</p>"
            ),
        }

    if template_code == "management_briefing_email":
        return {
            "subject": f"[Management Briefing] {context['title']}",
            "body_html": f"<h1>{context['title']}</h1><p>{context['headline']}</p>",
        }

    return {
        "subject": f"[Report] {context['title']}",
        "body_html": f"<h1>{context['title']}</h1><p>Report available.</p>",
    }
