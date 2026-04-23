from __future__ import annotations


def build_production_runbook() -> dict:
    return {
        "purpose": {
            "question": "How do we keep the system stable under failure, latency, and uncertainty?",
            "mode": "controlled_evolution",
            "principles": [
                "prefer shadow mode over autonomous execution",
                "validate AI decisions against the digital twin before promotion",
                "require audit trails for every policy and action decision",
                "keep humans in the loop for P1 and policy-sensitive changes",
            ],
        },
        "critical_components": [
            "API / BFF",
            "Workers (analytics / MARL / swarm)",
            "Queue (Redis/Postgres)",
            "Database (PostgreSQL)",
            "Event system",
            "Digital twin",
            "Safety layer",
            "Frontend control surface",
        ],
        "incident_classification": [
            {
                "severity": "P1",
                "name": "System Integrity Risk",
                "symptoms": [
                    "uncontrolled swarm behavior",
                    "unsafe decision execution",
                    "runaway entropy increase",
                ],
                "immediate_actions": [
                    "enable kill switch",
                    "disable autonomous execution",
                    "switch to shadow mode only",
                ],
                "diagnostics": [
                    "check swarm consensus rate",
                    "check decision conflict rate",
                    "inspect last 50 decisions",
                ],
                "recovery": [
                    "reset swarm agents",
                    "reload last stable MARL policy",
                    "reduce agent count",
                ],
            },
            {
                "severity": "P2",
                "name": "Intelligence Degradation",
                "symptoms": [
                    "MARL not learning",
                    "wrong recommendations",
                    "entropy model incorrect",
                ],
                "immediate_actions": [
                    "disable MARL inference",
                    "switch to baseline heuristic mode",
                ],
                "diagnostics": [
                    "compare AI vs human outcomes",
                    "inspect reward function",
                    "check training dataset drift",
                ],
                "recovery": [
                    "retrain using digital twin",
                    "adjust reward weights",
                    "validate with shadow replay",
                ],
            },
            {
                "severity": "P3",
                "name": "Performance Issues",
                "symptoms": [
                    "queue backlog",
                    "slow workers",
                    "delayed UI updates",
                ],
                "immediate_actions": [
                    "scale workers up",
                    "prioritize P1 partitions",
                    "pause low-priority jobs",
                ],
                "diagnostics": [
                    "check job duration histogram",
                    "check slow modules",
                    "inspect DB locks",
                ],
                "recovery": [
                    "rebalance partitions",
                    "reduce non-critical concurrency",
                    "restart unhealthy workers",
                ],
            },
            {
                "severity": "P4",
                "name": "Cosmetic / UI",
                "symptoms": [
                    "dashboard rendering issues",
                    "non-critical visual regressions",
                ],
                "immediate_actions": [
                    "log issue",
                    "continue normal operations",
                ],
                "diagnostics": [
                    "check frontend build",
                    "review latest UI deploy",
                ],
                "recovery": [
                    "patch frontend",
                    "ship minor hotfix",
                ],
            },
        ],
        "daily_operations_checklist": [
            "queue depth stable",
            "job failure rate below 2%",
            "entropy trend stable or decreasing",
            "decision approval rate above 60%",
            "swarm conflict rate low",
            "no policy violations",
        ],
        "weekly_validation_loop": [
            "run 100+ digital twin simulations",
            "compare MARL vs baseline",
            "review rejected decisions",
            "tune reward function",
            "update policy version",
        ],
        "deployment_safety_rules": {
            "never_deploy": [
                "untested MARL policy",
                "new swarm logic without shadow test",
                "new module without validation pack",
            ],
            "always": [
                "run digital twin validation",
                "run shadow replay",
                "deploy gradually",
            ],
        },
        "shadow_mode_rules": [
            "production is observed",
            "AI is simulated",
            "promote only after accuracy is proven over time",
        ],
        "key_metrics": {
            "stability": [
                "entropy trend",
                "chaos score",
                "incident cascade rate",
            ],
            "intelligence": [
                "decision acceptance rate",
                "reward improvement",
                "MARL convergence",
            ],
            "system": [
                "queue depth",
                "job latency",
                "failure rate",
            ],
        },
        "safety_guarantees": [
            "no execution without approval",
            "no direct infra mutation from AI",
            "full audit trail",
            "replay capability",
        ],
        "emergency_procedure": [
            "disable autonomy",
            "stop swarm agents",
            "stop MARL inference",
            "continue analytics only",
            "investigate offline using digital twin",
        ],
        "human_in_the_loop": [
            "review AI decisions",
            "validate impact",
            "override when needed",
            "provide feedback as training signal",
        ],
        "continuous_improvement_loop": [
            "real system -> logs -> digital twin",
            "digital twin -> training -> MARL",
            "MARL -> shadow -> validation",
            "validation -> production",
        ],
        "operating_mode": "controlled_evolution_mode",
    }

