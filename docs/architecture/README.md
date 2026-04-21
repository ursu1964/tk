# Architecture Notes

This directory holds the working architecture for the incident analytics platform.

## Focus Areas

- domain boundaries
- API contracts
- data model evolution
- local development workflow
- analytics and forecasting extension points

## Initial Decisions

- Keep business logic out of the frontend.
- Keep analytics logic out of the middleware.
- Put all domain behavior in the backend.
- Treat PostgreSQL as the system of record.

## Suggested Files

- `docs/architecture/context.md`
- `docs/architecture/domain-model.md`
- `docs/architecture/api-contracts.md`
- `docs/architecture/local-dev.md`
- `docs/architecture/adr/0001-repo-structure.md`
