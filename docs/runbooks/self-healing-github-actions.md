# Self-Healing GitHub Actions

This runbook documents the controlled self-healing automation chain.

## Objective

Detect, diagnose, propose, validate, approve, apply, verify, and rollback with strict production gates.

## Workflow Set

- `detect-and-diagnose.yml`
- `propose-fix.yml`
- `validate-fix.yml`
- `approval-gate.yml`
- `deploy-controlled.yml`
- `verify-release.yml`
- `rollback-on-failure.yml`

## Responsibilities

| Workflow | Responsibility | Key evidence |
|---|---|---|
| `detect-and-diagnose.yml` | Collect failure context and classify the issue | logs, endpoint failures, commit SHA, deployment metadata |
| `propose-fix.yml` | Generate a minimal bounded fix plan | diagnosis summary, patch recommendation, rollback notes |
| `validate-fix.yml` | Prove the fix in CI before any apply action | test reports, build logs, validation summary |
| `approval-gate.yml` | Enforce manual production approval | environment protection evidence |
| `deploy-controlled.yml` | Apply the approved change in a controlled environment | deployment metadata, release trace |
| `verify-release.yml` | Confirm live health, observability, and verdict consistency | health checks, smoke artifact, Reports UI check |
| `rollback-on-failure.yml` | Restore the previous stable release if verification fails | rollback trace, post-rollback smoke artifact |

## Control Flow

Detect -> Diagnose -> Propose -> Validate -> Approve -> Apply -> Verify -> Rollback

## Safety Rules

- No production change without validation.
- No production change without approval.
- No autonomy outside shadow-mode rules.
- No rollback bypass.
- No audit bypass.
- Reports UI is evidence-only; the backend and live cluster are authoritative.

## Evidence Model

Each workflow writes JSON and Markdown evidence artifacts via `scripts/self_healing_handoff.py`.
`scripts/render_release_report.py` can combine those artifacts with smoke and gate outputs into a live release report snapshot.
The final release evidence is archived in:

- [`docs/reports/release-report.md`](../reports/release-report.md)
- [`docs/reports/self-healing-log.md`](../reports/self-healing-log.md)

## Approval Boundary

- Manual approval is required before any production-impacting apply step.
- Environment protection rules must guard `approval-gate.yml`.
- Verification failure must route to rollback automatically.
