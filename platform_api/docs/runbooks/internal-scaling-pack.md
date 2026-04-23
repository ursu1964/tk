# Internal Scaling Pack

## Goal
Scale the platform internally across multiple teams without turning the shared core into a per-team fork.

## Principles
- Keep the core engine shared and standardized.
- Isolate tenant data, metrics, advisories, and simulation runs by `tenant_id`.
- Allow controlled team customization through tenant config.
- Roll out vertically to one strong pilot team before expanding horizontally.

## Tenant Boundary
- Each team gets its own `tenant_id`.
- Team-scoped resources include incidents, metrics, simulation runs, approvals, action events, and policy rules.
- Default tenant remains available for legacy workflows.

## Team Configuration
- `systems`: the team-owned services and hosts
- `thresholds`: entropy and instability thresholds
- `allowed_actions`: actions the team can use
- `advisory_context`: team-specific context for explanation and routing

## Pilot Rollout
1. Pick a high-pain, technically mature SRE or DevOps team.
2. Run the platform in shadow/advisory mode first.
3. Measure MTTR, advisory acceptance, and operator feedback.
4. Convert the pilot workflow into the team template.
5. Expand to adjacent teams with shared dependencies.

## Internal Champion Model
- Pain owner: the on-call engineer who feels the problem directly.
- Tech influencer: the respected skeptic who validates the tool.
- Manager: the owner who cares about MTTR and reliability.

## Adoption Rule
- Adoption is earned, not mandated.
- No team should be forced into the platform without a local champion and a measurable pain point.
