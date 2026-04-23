from __future__ import annotations


PRESSURE_WEIGHTS = {
    1: 16,
    2: 8,
    3: 4,
    4: 2,
    5: 1,
}


def calculate_pressure_score(incidents: list) -> dict:
    active_incidents = [incident for incident in incidents if getattr(incident, "active", False)]
    pressure_count = len(active_incidents)

    score = 0
    p1_count = 0
    p2_count = 0

    for incident in active_incidents:
        priority = getattr(incident, "priority", 5) or 5
        score += PRESSURE_WEIGHTS.get(priority, 1)
        if priority == 1:
            p1_count += 1
        elif priority == 2:
            p2_count += 1

    return {
        "pressure_count": pressure_count,
        "pressure_score": score,
        "p1_count": p1_count,
        "p2_count": p2_count,
    }

