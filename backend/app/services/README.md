# Services

Application services orchestrate domain behavior and transactions.

They should:

- coordinate repositories
- enforce cross-entity workflows
- publish domain events where needed

They should not:

- contain raw persistence code
- implement UI behavior
- leak transport-specific details
