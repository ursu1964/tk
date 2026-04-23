# Execution Plan and Audit

This document tracks the current implementation plan, the audit gates for each step, and the next safe actions to take.

## Operating Rule

Do not add new capability until the current layer is:
- anchored
- observable
- replayable
- understandable to operators

## Step 1 - Internal Contract System

Purpose:
- define the shared objects, events, anchors, and contracts for the platform.

Audit:
- Are all domain objects anchored?
- Are events immutable and versioned?
- Is every state transition traceable?
- Are frontend, backend, and workers separated by contract?

Status:
- done

## Step 2 - Service-Runtime Maturity Layer

Purpose:
- make long-running work async, partition-aware, and dead-letter visible.

Audit:
- Are jobs partitioned by tenant, environment, and priority?
- Are retries bounded?
- Are dead letters visible and recoverable?
- Can workers operate without business logic?

Status:
- done

## Step 3 - Incident Detail Enrichment

Purpose:
- make the incident the central execution and navigation anchor.

Audit:
- Does incident detail include related servers, applications, and events?
- Can operators move from incident to infrastructure and back?
- Is the detail view projection-driven?

Status:
- done

## Step 4 - Analytics / ML Analysis Layer

Purpose:
- turn incident and topology data into interpretable intelligence.

Audit:
- Are model outputs explainable?
- Are model versions stored?
- Are scores tied to anchors?
- Is the operator shown why, not just what?

Status:
- done enough for current topology intelligence, forecasting, and advisories

## Step 5 - Observability / Audit / Replay Layer

Purpose:
- make every important action traceable and replayable.

Audit:
- Can we trace command -> job -> worker -> result -> projection?
- Are audit records immutable?
- Are dead letters visible?
- Can replay reconstruct a prior run?

Status:
- largely present, with request-level trace IDs now preserved into event payloads and worker anchors

Hardening note:
- replay UX is still split across operational views, but the trace spine itself now reaches the event store and worker lifecycle events

## Step 6 - UI Control Surface / Operator Workflow Layer

Purpose:
- give operators a clear decision surface with simulation-first flow.

Audit:
- Does the UI answer what, why, and what next?
- Is simulation required for medium/high risk?
- Is the live event stream situational instead of noisy?

Status:
- done

## Step 7 - Chaos-Aware Predictive Engine + Scenario Simulation

Purpose:
- compare baseline vs intervention and forecast impact.

Audit:
- Is the predictive run anchored to an incident?
- Is baseline vs scenario visible?
- Are topology hints shown?
- Are results replayable?

Status:
- done

## Step 8 - Predictive Replay + Audit Refinement

Purpose:
- make forecast history inspectable and replayable.

Audit:
- Can operators open a prior forecast from replay?
- Can they jump from forecast back to audit timeline?
- Is the predictive run stored durably?

Status:
- done

## Step 9 - Surface Simplification

Purpose:
- reduce clutter and sharpen the trust surface.

Audit:
- Does the main sidebar stay focused?
- Are governance/support pages still accessible?
- Did we preserve direct routes?

Status:
- done

## Step 27 - Advanced AI: RL + Adaptive Policies + Swarm + Orchestration

Purpose:
- add shadow-first adaptive policies, swarm coordination, orchestration, and a safe learning loop.

Audit:
- Is the learning problem explicit and anchored?
- Are rules still the safety boundary?
- Is shadow mode isolated from production execution?
- Are outcomes replayable and auditable?
- Is swarm disagreement detected before action?
- Does drift block promotion or force advisory mode?

Status:
- planned

Safety controls:
- bounded actions
- rollback available where supported
- shadow mode first
- anomaly detection on swarm decisions
- drift-aware promotion gating

## Cognitive System Convergence

Target shape:
- `Sensor Agent` -> ingest incidents, events, and logs
- `Graph Agent` -> build and update topology
- `Analysis Agent` -> run ML, GNN, chaos, and anomaly scoring
- `Reasoning Agent` -> explain why and what should happen next
- `Planning Agent` -> turn reasoning into a bounded plan
- `Execution Agent` -> call infra agents and enforce policy
- `Critic Agent` -> validate the decision before action
- `Memory Agent` -> store and retrieve prior incidents, actions, and outcomes

Communication model:
- event-driven bus
- incident detected -> graph updated -> analysis ready -> reasoning requested -> plan generated -> action executed -> feedback recorded

Core safety rule:
- all new cognition stays shadow-first until the reasoning, planning, and memory chain is replayable and auditable

Deployment shape:
- Frontend
- API gateway / BFF
- cognitive layer
- execution layer
- data layer
- observability layer

Data / training pipeline:
- raw incidents, metrics, topology, and logs
- cleaning and feature engineering
- graph construction
- training and evaluation
- deployment behind gating and shadow mode

Audit gate:
- does every agent have a single responsibility?
- are event transitions replayable?
- is memory versioned and anchored?
- can execution still be blocked by policy or rollback?

Done when:
- the cognitive roles are explicit
- the event chain is durable and replayable
- memory and reasoning are inspectable
- execution remains gated

## Soft Module Infrastructure Audit

Current mapping:
- RL and forecasting live across `app/prediction`, `app/marl`, and `app/mlops`.
- Swarm and digital-twin simulation live across `app/digital_twin` and `app/simulation`.
- Orchestration and safety live across `app/services/orchestration_service.py`, `app/runtime/autonomy`, and `app/mlops/governance`.

Gap found:
- there is no single `app/ai` facade yet, so the soft modules are functional but not presented as one explicit operating layer.
- this is an integration gap, not a safety gap.

Rollout plan:
1. Add a thin `app/ai` facade that re-exports the existing RL, swarm, orchestration, simulation, and safety entry points without changing execution behavior.
2. Keep all new AI work shadow-first by default.
3. Require drift-aware promotion gates before any model is considered active.
4. Keep swarm disagreements advisory-only unless consensus is strong enough to pass the safety threshold.
5. Add tests for:
   - policy selection
   - swarm consensus and conflict detection
   - advisory-only fallback
   - drift-based promotion rejection
6. Only after those checks pass, wire UI surfaces for operator visibility.

Enablement gate:
- the facade must remain non-destructive
- shadow mode must remain the default
- no autonomous execution path may bypass policy validation or rollback checks
- the unified promotion gate must combine deployment readiness, observability, production verification, live rollout proof, and shadow-mode evidence before any promotion
- the unified gate is now exposed at `/health/promotion-gate`; live cluster proof is still required before it can be trusted for production promotion

## Current Gaps

1. Unified replay narrative
- The audit/replay layer is functional, but it still mixes autonomy history, event lineage, dead letters, and predictive replay.

2. Predictive run detail
- Stored predictive runs are visible, but a dedicated run detail page would make replay and inspection cleaner.

3. Surface trimming
- Some legacy or support pages are still useful, but should remain secondary to the operator core.

4. More chart-first comparison
- The forecasting comparison is better now, but could still be made more visual for quick scanning.

5. Chapter 27 implementation
- RL, adaptive policies, swarm coordination, and orchestration still need to be built as a separate shadow-first slice.

6. Soft module safety controls
- swarm conflict detection and advisory-only fallback are still being hardened
- drift should block promotion and force fallback/advisory mode when the model becomes stale
- the system still needs a thin `app/ai` facade to make the RL/simulation/swarm stack easier to reason about as one layer

## Gap Register Update

- `GAP-002` shadow mode gate: **remediated** with persisted shadow decisions and a shadow-status endpoint.
- `GAP-001` deployment verification: **remediated in-app / rehearsal-backed** with production-verification, rollout-rehearsal, and live-rollout proof endpoints plus UI cards; real cluster rollout still needs live validation.
- `GAP-006` production observability rollout: **remediated in-app / rehearsal-backed** with explicit Prometheus, Grafana dashboard, and alert visibility checks plus a cluster smoke job and artifact summary; target-cluster validation still needs live rollout proof.
- Next highest-priority gap remains the live cluster rollout and production observability verification in the target environment.

## Hardening Status

The last hardening pass closed the main security and observability gaps:
- JWT-backed auth now replaces the local token-role map at the API boundary.
- Request trace IDs are preserved into action, webhook, queue, worker, and event-store payloads.
- Chaos testing now has a deterministic regression and CI coverage.

Remaining work is mostly usability and operator-flow polish:
- unified replay narrative
- dedicated predictive run detail view
- continued surface trimming
- Chapter 27 implementation, starting with contracts and shadow mode

Soft-module safety plan:
- keep RL shadow-first
- keep swarm consensus bounded
- keep drift gating on promotion
- keep over-automation disabled when disagreement is high

## Closed Gaps Vs Remaining Polish

| Closed Gaps | Remaining Polish |
|---|---|
| Observability is in place, with metrics, traces, audit logs, and trace context in worker/event payloads. | Unify the replay narrative across autonomy history, event lineage, dead letters, and predictive replay. |
| Chaos testing has a deterministic regression and CI coverage. | Add richer chaos/production drill views only if needed for ops maturity. |
| RBAC is JWT-backed at the API boundary. | Add full external IdP federation only if the deployment requires it. |
| Traceability now survives into queue, worker, and event-store payloads. | Build a dedicated predictive run detail page for faster inspection. |
| Core operator pages are in place. | Keep trimming secondary/support surfaces and move toward chart-first comparison. |
| Chapter 27 is planned as a shadow-first feature slice. | Build RL contracts, shadow mode, consensus, and human-in-the-loop controls before any autonomous execution. |

## Remaining Polish Backlog

| Area | Backlog | Why it matters | Priority |
|---|---|---|---|
| Replay UX | Unify the replay narrative across autonomy history, event lineage, dead letters, and predictive replay. | Helps operators follow one coherent incident story. | High |
| Predictive detail | Keep the dedicated predictive run detail page chart-first and easier to scan. | Reduces time to inspect forecasted impact. | High |
| Surface trimming | Continue trimming secondary/support pages that distract from the operator core. | Keeps the trust surface focused. | Medium |
| Comparison views | Make baseline vs scenario comparison more visual. | Faster judgment under time pressure. | Medium |
| Enterprise rollout | Replace the production pipeline scaffold with real deploy targets when ready. | Makes release automation production-grade. | Medium |

## Chapter 27 Risk Audit

| Risk | Current Control | Residual Gap |
|---|---|---|
| RL instability | Drift-aware promotion gating and shadow-first learning path. | Need policy selection tests and episode-level drift monitoring. |
| Swarm conflicts | Consensus and conflict scoring in the swarm adapter. | Need richer consensus strategies if agent count grows. |
| Over-automation | Advisory-only fallback when disagreement is high. | Need UI controls to make advisory mode obvious. |
| Drift | Promotion rejects models with elevated drift. | Need drift trend alerts before promotion time. |

## Option B Implementation Checklist

### 1) Real LSTM Training

Files to change:
- `platform_api/app/prediction/models/lstm_model.py`
- `platform_api/app/prediction/pipelines/`
- `platform_api/app/mlops/training/training_runner.py`
- `platform_api/app/mlops/training/replay_buffer.py`
- `platform_api/app/mlops/evaluation/metrics.py`
- `platform_api/app/mlops/governance/versioned_model.py`

Implementation notes:
- keep the current lightweight prediction path as the baseline
- add a trainable sequence model for historical incident windows
- store model version, dataset version, and evaluation metrics
- publish the trained artifact only to shadow inference first

Audit test:
- does the model train on versioned historical windows?
- are outputs reproducible from the stored artifact and dataset version?
- does promotion stay blocked unless evaluation thresholds pass?

Done when:
- the LSTM is trainable
- evaluation is stored
- promotion remains shadow-first and gated

### 2) Topology GNN

Files to change:
- `platform_api/app/domain/topology/graph.py`
- `platform_api/app/domain/topology/propagation.py`
- `platform_api/app/prediction/features/feature_engineering.py`
- `platform_api/app/services/topology_intelligence_service.py`
- `platform_api/app/digital_twin/integration/marl_adapter.py`
- `platform_api/app/digital_twin/integration/pipeline_adapter.py`

Implementation notes:
- build a graph snapshot from incident/server/application/event links
- compute propagation influence and root-cause scores
- feed graph-derived features into prediction and advisory
- keep the GNN path advisory-only until explainability is acceptable

Audit test:
- is every graph input anchored to an incident/topology snapshot?
- can the output explain which nodes/edges contributed most?
- does the GNN path remain non-executing?

Done when:
- graph features are versioned and replayable
- output is usable in prediction and replay views
- no execution path depends on GNN alone

### 3) Anomaly Detection

Files to change:
- `platform_api/app/digital_twin/integration/anomaly_detector.py`
- `platform_api/app/mlops/governance/drift_policy.py`
- `platform_api/app/observability/`
- `platform_api/app/modules/`
- `platform_api/app/services/observability_service.py`

Implementation notes:
- score entropy spikes, swarm disagreement, and prediction drift
- downgrade autonomy to advisory-only when anomaly scores are high
- surface anomaly scores in the audit/replay and forecasting flows

Audit test:
- do anomalies reduce autonomy rather than increase it?
- are anomaly scores visible in stored events and replay?
- does drift still block promotion?

Done when:
- anomaly scores are persisted
- advisory-only fallback is enforced
- drift and swarm disagreement are visible to operators

### 4) Shadow-Only Integration

Files to change:
- `platform_api/app/ai/pipeline.py`
- `platform_api/app/services/predictive_service.py`
- `platform_api/app/mlops/governance/policies.py`
- `platform_api/app/runtime/autonomy/execution_engine.py`
- `platform_api/app/services/action_center_service.py`

Implementation notes:
- keep the new ML depth wired through the `app/ai` facade
- use shadow mode as the default execution path
- block high-risk actions unless approval is present
- preserve rollback checks as the last guardrail

Audit test:
- can the pipeline run without producing any live infra change?
- does a high-risk action stay blocked without approval?
- does rollback still work when supported?

Done when:
- shadow mode is the default
- policy validation remains mandatory
- the new ML path cannot bypass rollback or approval

### 5) Tests Before UI

Files to change:
- `platform_api/tests/test_ai_facade.py`
- `platform_api/tests/test_swarm_safety.py`
- `platform_api/tests/test_marl_validation.py`
- add new tests beside the affected modules as needed

Implementation notes:
- add tests for model training, graph features, anomaly scoring, and gating
- verify that shadow mode is non-destructive
- verify that promotion is blocked when thresholds are violated

Audit test:
- does each new capability have a deterministic regression test?
- do all tests pass before any UI changes land?

Done when:
- the full Option B path is test-backed
- no UI changes are merged before the tests pass

### 6) Surface in Forecasting / Replay

Files to change:
- `frontend/src/pages/ForecastingPage.tsx`
- `frontend/src/pages/PredictiveRunDetailPage.tsx`
- `frontend/src/pages/AuditReplayPage.tsx`
- `frontend/src/components/charts/`
- `frontend/src/components/reports/`

Implementation notes:
- expose LSTM / GNN / anomaly outputs as operator-friendly panels
- keep the view chart-first and replayable
- show confidence, risk, and coverage clearly

Audit test:
- can operators understand the output without reading raw JSON?
- do the new panels still replay the same anchors and versions?
- does the UI remain advisory-first?

Done when:
- operators can inspect the new ML depth in the forecasting and replay surfaces
- the UI stays anchored to the same incident and model versions
- the trust surface remains shadow-first

## Option C Implementation Checklist

### 1) D3 Topology Graph

Files to change:
- `frontend/src/pages/TopologyPage.tsx`
- `frontend/src/components/charts/`
- `frontend/src/components/incidents/IncidentRelatedServersSection.tsx`
- `frontend/src/components/incidents/IncidentRelatedApplicationsSection.tsx`
- `frontend/src/components/incidents/IncidentRelatedEventsSection.tsx`
- `frontend/src/api/topology.ts`
- `frontend/src/api/incidents.ts`

Implementation notes:
- build a D3-driven graph view from existing topology and incident APIs
- keep the graph projection-driven
- preserve incident/server/application/event anchors in node metadata

Audit test:
- does every node and edge come from existing API data?
- can operators drill from graph to incident detail?
- does the graph avoid inventing new state?

Done when:
- the topology graph is interactive
- it stays anchored to existing data contracts
- it does not bypass the backend truth source

### 2) Heatmaps

Files to change:
- `frontend/src/components/charts/`
- `frontend/src/components/reports/ObservabilitySummaryCard.tsx`
- `frontend/src/components/reports/RuntimeHealthCard.tsx`
- `frontend/src/components/reports/AgentCoordinationCard.tsx`
- `frontend/src/pages/SystemStabilityPage.tsx`

Implementation notes:
- add heatmaps for incident pressure, entropy / chaos, agent activity, and queue backlog
- keep the visualization compact and fast to scan
- reuse existing metrics and report projections

Audit test:
- do the heatmaps reflect the same backend truth as the cards?
- are the labels understandable in seconds?
- do they stay readable at operator glance speed?

Done when:
- the heatmaps reduce time to decision
- the data still comes from existing projections
- the operator can spot pressure and instability quickly

### 3) Scenario Builder

Files to change:
- `frontend/src/pages/ForecastingPage.tsx`
- `frontend/src/pages/PredictiveRunDetailPage.tsx`
- `frontend/src/pages/SimulationPage.tsx`
- `frontend/src/components/control/SimulationModal.tsx`
- `frontend/src/api/predictive.ts`
- `frontend/src/api/analytics.ts`

Implementation notes:
- build a UI for constructing scenarios from existing forecasting / simulation APIs
- keep scenario inputs anchored to incidents and topology
- show baseline, scenario, and consequence before approval

Audit test:
- does the scenario builder feed the same predictive pipeline?
- is the preview visible before a run starts?
- can the scenario be replayed later with the same anchors?

Done when:
- operators can build and compare scenarios without leaving the trust surface
- the scenario builder remains advisory-first
- no new state path is introduced outside the contract

## Option D Implementation Checklist

### 1) Multi-tenant SaaS UI

Files to change:
- `frontend/src/pages/TenantConsolePage.tsx`
- `frontend/src/api/tenants.ts`
- `frontend/src/components/layout/Sidebar.tsx`
- `frontend/src/components/layout/Header.tsx`

Implementation notes:
- make tenant context visible everywhere the operator needs it
- keep tenant scoping aligned with backend tenant isolation
- do not duplicate auth logic in the browser

Audit test:
- does every tenant-scoped page show the active tenant clearly?
- do tenant switches preserve the backend tenant boundary?
- does the UI avoid cross-tenant leakage?

Done when:
- tenant context is obvious
- page data respects tenant isolation
- the UI mirrors backend scoping

### 2) RBAC UI

Files to change:
- `frontend/src/pages/ActionCenterPage.tsx`
- `frontend/src/pages/ReportsPage.tsx`
- `frontend/src/components/reports/ApprovalWorkflowCard.tsx`
- `frontend/src/components/reports/RoleActionPanel.tsx`
- `frontend/src/components/reports/GovernanceStatusBanner.tsx`

Implementation notes:
- show which actions are available for the current role
- hide or disable privileged actions when policy blocks them
- mirror backend role decisions instead of guessing in the browser

Audit test:
- do the visible actions match the backend authorization result?
- are high-risk actions disabled until approval is granted?
- do roles stay understandable to operators?

Done when:
- the UI reflects RBAC accurately
- privileged actions are gated clearly
- the browser never becomes the source of truth

### 3) Audit Dashboards

Files to change:
- `frontend/src/pages/AuditReplayPage.tsx`
- `frontend/src/pages/ReportsPage.tsx`
- `frontend/src/components/reports/DeliveryTraceabilityCard.tsx`
- `frontend/src/components/reports/ReportAuditTrailCard.tsx`
- `frontend/src/components/reports/DeadLetterQueueCard.tsx`
- `frontend/src/components/reports/RuntimeHealthCard.tsx`

Implementation notes:
- surface execution history, approval flow, rollback history, and trace / correlation visibility
- keep audit views replayable and filterable by anchor
- make the dashboard useful to both operators and auditors

Audit test:
- can the operator follow the full command -> job -> worker -> action -> audit chain?
- can they see approvals, rollbacks, and dead letters in one story?
- is the dashboard readable without raw database access?

Done when:
- audit dashboards are first-class operator surfaces
- replay and audit stay linked
- traceability is visible without leaving the UI

Safety gate:
- Option C can be fully visual.
- Option D must mirror backend authorization and tenant scoping exactly.
- neither option may introduce a second source of truth for policy or identity.

## Recommended Next Actions

1. Build the `app/ai` facade as a non-destructive wrapper over existing modules.
2. Build a dedicated predictive run detail view.
3. Unify the audit/replay narrative around command -> job -> worker -> prediction -> advisory.
4. Keep reducing duplicate surfaces.
5. Promote chart-first comparison where operators need quick judgment.
6. Implement Chapter 27 as a separate shadow-first feature slice with tests before UI.

## Done Definition

A step is complete only when:
- it has a clear contract
- it has a visible UI or API surface
- it is auditable
- it is replayable
- it does not duplicate an existing control path

## Audit Summary

### Executive Summary

- System maturity: high scaffold, medium production readiness
- Alignment score: 82%
- Critical risks:
  - production rollout is scaffolded, not cluster-verified
  - shadow mode is in code, but not yet run as a 30-day operating gate
  - RL and swarm still contain heuristic fallbacks in some paths
  - frontend now uses route-level and section-level code splitting in Reports, but additional trimming remains optional

### Reality vs Documentation

| Domain | Current | Expected | Status | Notes |
|---|---|---|---|---|
| Architecture | Incident-centric FastAPI backend, runtime workers, predictive/control/twin layers, React frontend | Autonomous SRE platform with closed-loop control | PARTIAL MATCH | Core layers exist; some are still heuristic |
| UI | Forecasting, RL training, control, decision, live runtime events | Operator workflow with live feedback | MATCH | UI flow is wired and buildable |
| Backend | Control service, decision service, predictive insight, twin validation, event store | Observe -> analyze -> predict -> decide -> act -> verify -> learn | PARTIAL MATCH | Loop exists; learning is still partly synthetic |
| Events | Runtime events, control events, predictive events, simulation events | Fully traced event spine | MATCH | Event catalog and WebSocket flow are in place |
| CI/CD | Local compile/test/build and k8s manifests | Production-grade rollout gates | PARTIAL MATCH | Deployment is scaffolded, not cluster-proven |

### Gap Register

1. Production deployment not yet proven in a live cluster.
2. 30-day shadow mode is not operationalized as a release gate.
3. RL decisioning still has heuristic fallback behavior.
4. Frontend Reports is now section-split for performance; further trimming is optional.
5. Some runtime safety depends on lazy import guards and Python 3.9 compatibility fixes.

### Dependency Map

- Frontend depends on stable event payloads for live refresh.
- Backend control depends on decision service, incident detail service, policy checks, and twin validation.
- Event store depends on lazy model loading and reserved-column-safe mappings.
- CI/CD depends on local tests plus a separate cluster rollout to prove production readiness.

### CI/CD and Runtime Findings

- Backend compile passes.
- Focused backend runtime tests pass.
- Frontend production build passes.
- Model package import smoke passes.
- Kubernetes manifests and observability wiring exist, but production rollout is not yet verified.

### Step-by-Step Remediation Plan

1. Run a 30-day shadow mode and record decision accuracy, rollback rate, canary rejection rate, and override rate.
2. Execute one cluster deployment with rollback exercised and observability confirmed.
3. Replace heuristic decision edges with versioned trained policies where the data supports it.
4. Reduce the frontend main bundle with route-level and section-level code splitting.
5. Keep package imports lazy and compatibility-safe as new modules are added.

### Remaining Open Items

- Live cluster proof is still operational work and must be completed in the target environment.
- The 30-day shadow-mode validation still needs real-time evidence before any autonomy promotion.
- The next AI/agents chapter remains a roadmap item, not a required fix for this pass.
- The production-readiness assessment is recorded in [`docs/reports/production-readiness-assessment.md`](/home/user/tk/docs/reports/production-readiness-assessment.md).
