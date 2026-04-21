# Middleware

FastAPI layer that exposes HTTP endpoints and orchestrates backend calls.

## Responsibilities

- request parsing and validation
- authentication and authorization hooks
- pagination, filtering, and response shaping
- routing to backend services

## Not Allowed

- analytics algorithms
- forecasting logic
- business policy
- direct UI concerns

## Suggested Structure

```text
middleware/
  app/
    api/v1/routers/
    api/v1/schemas/
    config/
    auth/
    observability/
    adapters/
    clients/
```

## Next Step

Create health, incidents, servers, applications, events, correlations, forecasting, and reporting routers.
