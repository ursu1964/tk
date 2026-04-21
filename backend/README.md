# Backend

Domain and persistence core for the platform.

## Responsibilities

- incident, server, application, and event business rules
- correlation logic
- forecasting and reporting logic
- repository abstractions
- PostgreSQL persistence mapping

## Not Allowed

- HTTP concerns
- frontend presentation concerns
- middleware-level request orchestration

## Suggested Structure

```text
backend/
  app/
    domain/
    services/
    repositories/
    infrastructure/
    interfaces/
```

## Next Step

Start with `incidents`, `servers`, `applications`, and `events`, then add correlation and forecasting modules behind the same service boundary.
