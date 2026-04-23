from __future__ import annotations


def run_report_quality_checks(*, report: dict) -> list[dict]:
    checks: list[dict] = []

    analytics = report.get("analytics_summary", {})
    forecast = report.get("forecast_summary", {})
    executive = report.get("executive_summary", {})
    window = report.get("window", {})

    def add(code: str, severity: str, status: str, message: str) -> None:
        checks.append(
            {
                "check_code": code,
                "severity": severity,
                "status": status,
                "message": message,
            }
        )

    total_incidents = int(analytics.get("total_incidents", 0) or 0)
    hotspot_server_count = int(analytics.get("hotspot_server_count", 0) or 0)
    hotspot_application_count = int(analytics.get("hotspot_application_count", 0) or 0)
    wave_count = int(analytics.get("wave_count", 0) or 0)

    if total_incidents <= 0:
        add("ANALYTICS_EMPTY", "warn", "warn", "Analytics summary has no incidents in the selected window.")
    else:
        add("ANALYTICS_EMPTY", "info", "pass", "Analytics summary contains incident data.")

    if hotspot_server_count <= 0:
        add("HOTSPOTS_SERVER_EMPTY", "warn", "warn", "No hotspot servers were identified.")
    else:
        add("HOTSPOTS_SERVER_EMPTY", "info", "pass", "Hotspot server ranking is present.")

    if hotspot_application_count <= 0:
        add("HOTSPOTS_APPLICATION_EMPTY", "warn", "warn", "No hotspot applications were identified.")
    else:
        add("HOTSPOTS_APPLICATION_EMPTY", "info", "pass", "Hotspot application ranking is present.")

    if forecast.get("predicted_total_incidents", 0) < 0:
        add("FORECAST_NEGATIVE", "fail", "fail", "Forecast produced a negative incident count.")
    else:
        add("FORECAST_NEGATIVE", "info", "pass", "Forecast incident count is non-negative.")

    if forecast.get("recommended_staff", 0) < 0:
        add("STAFFING_INVALID", "fail", "fail", "Staffing recommendation is invalid.")
    elif forecast.get("recommended_staff", 0) == 0:
        add("STAFFING_ZERO", "warn", "warn", "Staffing recommendation is zero.")
    else:
        add("STAFFING_INVALID", "info", "pass", "Staffing recommendation is structurally valid.")

    if forecast.get("predicted_breaches", 0) < 0:
        add("BREACH_INVALID", "fail", "fail", "Breach forecast is invalid.")
    else:
        add("BREACH_INVALID", "info", "pass", "Breach forecast is structurally valid.")

    if not window.get("start_at") or not window.get("end_at"):
        add("WINDOW_INVALID", "fail", "fail", "Report window is incomplete.")
    else:
        add("WINDOW_INVALID", "info", "pass", "Report window is present.")

    if not executive.get("headline"):
        add("EXEC_SUMMARY_MISSING", "warn", "warn", "Executive summary headline is missing.")
    else:
        add("EXEC_SUMMARY_MISSING", "info", "pass", "Executive summary headline is present.")

    if wave_count <= 0:
        add("WAVES_EMPTY", "info", "warn", "No incident waves were detected in the selected window.")
    else:
        add("WAVES_EMPTY", "info", "pass", "Incident wave detection returned at least one wave.")

    return checks
