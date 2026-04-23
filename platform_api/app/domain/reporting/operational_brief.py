from __future__ import annotations


def build_operational_brief(*, analytics: dict, forecast: dict) -> dict:
    hotspots = analytics.get("hotspot_servers", [])
    app_hotspots = analytics.get("hotspot_applications", [])
    waves = analytics.get("incident_waves", [])
    priority_distribution = analytics.get("priority_distribution", {})
    growth_risk = forecast.get("growth_risk", {})
    staffing = forecast.get("staffing", {})
    breach_forecast = forecast.get("breach_forecast", {})

    wave_count = len([wave for wave in waves if wave.get("is_wave")])
    p1 = int(priority_distribution.get("p1", 0))
    p2 = int(priority_distribution.get("p2", 0))
    predicted_breaches = float(breach_forecast.get("predicted_breaches", 0.0))

    if growth_risk.get("level") in ("high", "critical"):
        current_posture = "Elevated"
    elif wave_count > 0 or p1 > 0:
        current_posture = "Watch"
    else:
        current_posture = "Stable"

    main_risk_drivers: list[str] = []
    if wave_count > 0:
        main_risk_drivers.append(f"{wave_count} incident wave bucket(s) detected")
    if p1 > 0:
        main_risk_drivers.append(f"{p1} P1 incident(s) in selected window")
    if p2 > 0:
        main_risk_drivers.append(f"{p2} P2 incident(s) in selected window")
    if predicted_breaches >= 1:
        main_risk_drivers.append("near-term breach volume is non-trivial")
    if staffing.get("recommended_staff", 0) >= 3:
        main_risk_drivers.append("capacity requirement is elevated")

    top_impacted_assets: list[str] = []
    if hotspots:
        top_impacted_assets.append(f"Server: {hotspots[0]['hostname']}")
    if app_hotspots:
        top_impacted_assets.append(f"Application: {app_hotspots[0]['name']}")

    near_term_expectation = (
        f"Expected incident volume is {staffing.get('predicted_total_incidents', 0)} "
        f"with growth risk assessed as {growth_risk.get('level', 'low')}."
    )

    recommended_actions: list[str] = []
    if staffing.get("recommended_staff", 0) >= 3:
        recommended_actions.append("Increase responder coverage for the next operating window.")
    if predicted_breaches >= 1:
        recommended_actions.append("Prioritize at-risk SLA cases and isolate breach-prone queues.")
    if hotspots:
        recommended_actions.append("Review the top hotspot server and suppress repeat-noise sources.")
    if app_hotspots:
        recommended_actions.append("Coordinate with application owners on the top unstable service.")

    if not recommended_actions:
        recommended_actions.append("Maintain current staffing and continue hotspot monitoring.")

    return {
        "current_posture": current_posture,
        "main_risk_drivers": main_risk_drivers,
        "top_impacted_assets": top_impacted_assets,
        "near_term_expectation": near_term_expectation,
        "recommended_actions": recommended_actions,
    }
