# Frontend

React trust-layer and operator control interface.

## Responsibilities

- render the command center, incident analysis, advisory, stability, and audit/replay screens
- express situation, impact, recommendation, confidence, and consequence
- manage client-side and URL state
- consume backend projections and event streams
- enforce simple UI legality through page/machine state

## Not Allowed

- business rules
- correlation logic
- forecasting logic
- direct database access
- direct infra mutation

## Current Control-Layer Structure

```text
frontend/
  src/
    app/
    api/
    components/
    control/
    features/
    hooks/
    machines/
    pages/
    styles/
```

## Operator Pages

- Command Center
- Incident Analysis
- Advisory Panel
- System Stability
- Audit & Replay

## Next Step

Keep new UI work aligned to the control primitives in `src/components/control/` and the machine contracts in `src/machines/`.
