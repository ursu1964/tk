# Production Runbook

## Operating Mode

Run the platform in `controlled_evolution_mode`.

Do not use autonomous execution mode for P1 or policy-sensitive actions until shadow validation and human review have passed.

## Purpose

This runbook defines what to do when the platform fails, slows down, or produces unsafe recommendations.

## Critical Components

- API / BFF
- Workers for analytics, MARL, and swarm coordination
- Queue layer
- PostgreSQL
- Event stream
- Digital twin
- Safety controls
- Frontend control surface

## Incident Classes

### P1 - System Integrity Risk

Symptoms:

- uncontrolled swarm behavior
- unsafe decision execution
- runaway entropy increase

Immediate actions:

1. Enable the kill switch.
2. Disable autonomous execution.
3. Switch to shadow mode only.

### P2 - Intelligence Degradation

Symptoms:

- MARL not learning
- repeated wrong recommendations
- entropy model drift

Immediate actions:

1. Disable MARL inference.
2. Switch to baseline heuristic mode.

### P3 - Performance Issues

Symptoms:

- queue backlog
- slow workers
- delayed UI updates

Immediate actions:

1. Scale workers up.
2. Prioritize P1 partitions.
3. Pause low-priority jobs.

### P4 - Cosmetic / UI

Symptoms:

- visual regressions
- non-critical rendering issues

Immediate actions:

1. Log the issue.
2. Continue normal operations.

## Daily Checklist

- queue depth stable
- job failure rate below 2%
- entropy trend stable or decreasing
- decision approval rate above 60%
- swarm conflict rate low
- no policy violations

## Weekly Validation Loop

1. Run 100+ digital twin simulations.
2. Compare MARL vs baseline.
3. Review rejected decisions.
4. Tune reward function.
5. Update the policy version.

## Deployment Safety Rules

Never deploy:

- untested MARL policy
- new swarm logic without shadow testing
- new module without validation pack

Always:

- run digital twin validation
- run shadow replay
- deploy gradually

## Shadow Mode Rules

- Production is observed.
- AI is simulated.
- Promote only after accuracy is proven over time.

## Emergency Procedure

If the system behaves unpredictably:

1. Disable autonomy.
2. Stop swarm agents.
3. Stop MARL inference.
4. Continue analytics only.
5. Investigate offline using the digital twin.

