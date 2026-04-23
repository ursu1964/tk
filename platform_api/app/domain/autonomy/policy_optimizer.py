from __future__ import annotations


def optimize_policy(*, context: dict, tuning: dict, forecast: dict, anomaly: dict) -> dict:
    pressure = float(context.get("pressure", 0))
    base_freeze_threshold = 0.5
    base_deep_analysis_threshold = 0.8
    base_scale_threshold = 70.0

    tuning_factor = float(tuning.get("tuning_factor", 1.0))
    anomaly_score = float(anomaly.get("score", 0.0))
    forecast_peak = float(forecast.get("peak", pressure))

    adjusted_freeze_threshold = round(max(0.2, base_freeze_threshold - (anomaly_score * 0.15)), 2)
    adjusted_analysis_threshold = round(max(0.4, base_deep_analysis_threshold - (anomaly_score * 0.2)), 2)
    adjusted_scale_threshold = round(max(30.0, base_scale_threshold - ((forecast_peak / 100.0) * 8.0) - (tuning_factor - 1.0) * 10.0), 2)

    recommendations = []
    if anomaly_score >= 0.5:
        recommendations.append("increase analysis cadence")
    if forecast_peak >= pressure:
        recommendations.append("watch forecast peak before releasing further load")
    if tuning_factor < 1.0:
        recommendations.append("policy tuning has reduced confidence in aggressive actions")

    return {
        "base_thresholds": {
            "change_freeze": base_freeze_threshold,
            "deep_analysis": base_deep_analysis_threshold,
            "scale_workers": base_scale_threshold,
        },
        "adjusted_thresholds": {
            "change_freeze": adjusted_freeze_threshold,
            "deep_analysis": adjusted_analysis_threshold,
            "scale_workers": adjusted_scale_threshold,
        },
        "recommendations": recommendations or ["policy remains within default bounds"],
    }
