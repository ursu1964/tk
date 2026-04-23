from __future__ import annotations

ACTIONS = {
    "ESCALATE_ONCALL": {
        "type": "notification",
        "risk": "low",
        "label": "Escalate On-Call",
        "rollback_capable": True,
    },
    "DEEP_ANALYSIS": {
        "type": "job",
        "risk": "low",
        "label": "Run Deep Analysis",
        "rollback_capable": False,
    },
    "CHANGE_FREEZE": {
        "type": "policy",
        "risk": "medium",
        "label": "Apply Change Freeze",
        "rollback_capable": True,
    },
    "SCALE_ANALYTICS_WORKERS": {
        "type": "infrastructure",
        "risk": "high",
        "label": "Scale Analytics Workers",
        "rollback_capable": True,
    },
}
