# Agent Workflow Guide

This repository already includes a working multi-agent coordination stack.
Use it as a small, focused development team around each change.

## Quick Start

Choose the checklist by task type:
- ML analysis, MARL, predictive behavior -> ML Task Checklist
- Incident detail, topology, operator flow -> Incident Task Checklist
- Forecast, scenario comparison, baseline vs scenario -> Forecasting Task Checklist
- Audit trail, replay, dead letters, recovery -> Replay / Audit Task Checklist
- Page, component, or dashboard work -> UI Task Checklist

If you are unsure:
1. Start with `observability_agent`.
2. Add `forecast_agent` if the task involves risk or prediction.
3. Add `decision_agent` if the task involves policy or plan selection.
4. Add `diagnosis_agent` if the task might fail or drift.
5. Add `execution_agent` only when it is time to implement.

One-line rule:
- If the task is about data or signal quality, start with `observability_agent`.
- If the task is about risk or impact, start with `forecast_agent`.
- If the task is about action or policy, start with `decision_agent`.
- If the task is about a failure, start with `diagnosis_agent`.
- If the task is about shipping the change, use `execution_agent`.

## Decision Tree

Start here:

1. Is this about ML, MARL, or predictive behavior?
   - Yes -> use the **ML Task Checklist**
   - No -> go to step 2

2. Is this about an incident, topology, or operator workflow?
   - Yes -> use the **Incident Task Checklist**
   - No -> go to step 3

3. Is this about forecasting, scenario comparison, or baseline vs scenario?
   - Yes -> use the **Forecasting Task Checklist**
   - No -> go to step 4

4. Is this about audit, replay, dead letters, or recovery?
   - Yes -> use the **Replay / Audit Task Checklist**
   - No -> go to step 5

5. Is this about a page, component, or dashboard?
   - Yes -> use the **UI Task Checklist**
   - No -> go to step 6

6. If the task is still unclear:
   - start with `observability_agent`
   - then add `forecast_agent` if risk or prediction matters
   - then add `decision_agent` if policy or planning matters
   - then add `diagnosis_agent` if failure or drift is possible
   - then add `execution_agent` only when implementation starts

## What Exists

Backend agent stack:
- `observability_agent`
- `diagnosis_agent`
- `forecast_agent`
- `decision_agent`
- `execution_agent`

Coordinator:
- [`platform_api/app/agents/coordinator.py`](platform_api/app/agents/coordinator.py)

Message bus and persistence:
- [`platform_api/app/agents/core/message_bus.py`](platform_api/app/agents/core/message_bus.py)
- [`platform_api/app/models/agent_message_event.py`](platform_api/app/models/agent_message_event.py)
- [`platform_api/app/models/agent_memory.py`](platform_api/app/models/agent_memory.py)
- [`platform_api/app/models/agent_heartbeat.py`](platform_api/app/models/agent_heartbeat.py)

Frontend coordination view:
- [`frontend/src/components/reports/AgentCoordinationCard.tsx`](frontend/src/components/reports/AgentCoordinationCard.tsx)

## Practical Roles

Map the existing agents to development roles:

- `decision_agent` -> architect
  - defines structure, boundaries, and the next safe step
- `execution_agent` -> programmer
  - implements the code change
- `diagnosis_agent` -> debugger
  - inspects failures, regressions, and edge cases
- `observability_agent` -> analyst
  - checks traces, metrics, runtime health, and replay behavior
- `forecast_agent` -> forecaster
  - estimates risk, impact, and complexity before merge or ship

## Agent Cards

Use these as the role-specific quick reference.

### `observability_agent`

Purpose:
- checks signal quality, freshness, traceability, and replayability

Task checklist:
- verify inputs
- confirm anchors
- check trace quality
- identify noisy or missing data

Prompt template:
```text
Review the signals for this task.
Identify what is stable, noisy, missing, or misleading.
Confirm the anchors, versions, and replay path.
Return the smallest set of observability risks.
```

Done criteria:
- the signal is trustworthy enough to proceed

Handoff rule:
- hand off to `diagnosis_agent` if anything looks broken
- hand off to `forecast_agent` if the task depends on prediction

### `diagnosis_agent`

Purpose:
- finds failure points, regressions, missing anchors, and broken assumptions

Task checklist:
- inspect failures
- locate the break point
- check edge cases
- confirm what changed

Prompt template:
```text
Inspect this task for regressions or failure points.
Find the likely break point, missing anchor, or bad input.
State whether the issue is data, policy, or execution related.
Return only the actionable failure analysis.
```

Done criteria:
- the failure mode is understood well enough to fix or rerun

Handoff rule:
- hand off to `decision_agent` if a plan is needed
- hand off to `execution_agent` if the fix is already clear

### `forecast_agent`

Purpose:
- predicts impact, confidence, drift, and operational risk

Task checklist:
- estimate outcome
- compare against baseline
- score confidence
- identify drift or risk

Prompt template:
```text
Predict the near-term impact of this task.
Compare the forecast against the observed or baseline state.
Explain the confidence, risk, and expected drift.
Return a concise forecast with the safest interpretation.
```

Done criteria:
- the likely impact is clear enough to support a decision

Handoff rule:
- hand off to `decision_agent` if a choice must be made
- hand off to `observability_agent` if the inputs are weak

### `decision_agent`

Purpose:
- chooses the smallest safe plan and keeps the workflow ordered

Task checklist:
- define boundaries
- choose the next safe step
- minimize scope
- preserve contracts

Prompt template:
```text
Choose the smallest safe plan for this task.
State what should change, what should not change, and why.
Keep the scope narrow and the contracts intact.
Return the plan only, not the implementation.
```

Done criteria:
- there is a clear safe path forward

Handoff rule:
- hand off to `execution_agent` once the plan is approved
- hand off to `diagnosis_agent` if the plan is unclear or risky

### `execution_agent`

Purpose:
- implements the change and records the result

Task checklist:
- make the code change
- keep scope narrow
- avoid unrelated edits
- preserve anchors and contracts

Prompt template:
```text
Implement only the approved change.
Keep the scope narrow and the existing contracts intact.
Do not touch unrelated files or workflows.
Return the files changed and the outcome.
```

Done criteria:
- the change is implemented and the result is visible

Handoff rule:
- hand off to `diagnosis_agent` for verification
- hand off to `observability_agent` for audit and replay checks

## When To Use Each Agent

| Agent | Use it when | Avoid it when |
|---|---|---|
| `observability_agent` | You need signal quality, traceability, freshness, or replay checks. | The task is already fully understood and only needs implementation. |
| `diagnosis_agent` | You need failure analysis, regression hunting, or anchor verification. | There is no failure mode to inspect yet. |
| `forecast_agent` | You need risk, impact, confidence, or drift estimation. | The task is a pure code fix with no decision risk. |
| `decision_agent` | You need the smallest safe plan, scope control, or policy selection. | The implementation path is already obvious and low risk. |
| `execution_agent` | You are ready to implement the approved change. | The plan is not clear or the scope is still changing. |

## ML Task Playbook

Use this when the task is specifically about machine-learning analysis, MARL, or predictive behavior.

### 1. Feature Analysis

Agent order:
- `observability_agent`
- `diagnosis_agent`
- `forecast_agent`

Prompt:
- "Analyze the available signals, features, and topology inputs for this ML task."
- "Identify what is stable, noisy, missing, or misleading."
- "Summarize the features that should and should not be used."

### 2. Forecasting

Agent order:
- `forecast_agent`
- `observability_agent`
- `diagnosis_agent`

Prompt:
- "Predict the near-term impact of this incident or scenario."
- "Compare the forecast against the current observed state."
- "Explain the confidence, risk, and expected drift."

### 3. Shadow Evaluation

Agent order:
- `decision_agent`
- `forecast_agent`
- `observability_agent`

Prompt:
- "Run the policy in shadow mode only."
- "Compare MARL decisions against the baseline rule-based path."
- "Report the delta, confidence, and failure modes."

### 4. Training

Agent order:
- `decision_agent`
- `execution_agent`
- `diagnosis_agent`

Prompt:
- "Train the policy or model from the stored experience."
- "Keep anchors, replay, and versioning intact."
- "Report the outcome, metrics, and any drift risk."

### 5. Policy Comparison

Agent order:
- `forecast_agent`
- `decision_agent`
- `observability_agent`

Prompt:
- "Compare the baseline policy and the candidate ML policy."
- "Show the expected gain, risk, and operational cost."
- "Highlight where the ML policy is better or worse."

### 6. Debugging Failed Runs

Agent order:
- `diagnosis_agent`
- `observability_agent`
- `forecast_agent`

Prompt:
- "Investigate the failed ML or MARL run."
- "Find the likely failure point, missing anchor, or bad input."
- "State whether the failure is data, policy, or execution related."

### Practical Rule

For ML tasks, start with:
- `observability_agent` when the problem is data or signal quality
- `forecast_agent` when the problem is prediction or risk
- `decision_agent` when the problem is policy choice
- `execution_agent` when the problem is action or training execution
- `diagnosis_agent` when the problem is a failure or regression

## ML Task Checklist

Use this checklist for any ML-related change.

### Step 1 - Define The Task

- Write the ML task in one sentence.
- Pick one anchor:
  - incident
  - scenario
  - forecast
  - policy
  - replay
- State the expected output.

Example:
- "Compare the current forecast against a natural-language scenario for incident `INC-123`."

### Step 2 - Start With Signal Quality

- Ask `observability_agent` to review the inputs.
- Confirm the signal is complete, stable, and anchored.
- Remove or flag noisy data before moving on.

### Step 3 - Add Prediction Or Policy

- Ask `forecast_agent` if the task is about impact or trend.
- Ask `decision_agent` if the task is about policy choice or ranking.
- Keep the request narrow:
  - one model
  - one scenario
  - one output

### Step 4 - Run In Shadow Or Training Mode

- Use `marl_shadow_worker` for policy comparison.
- Use `marl_train_worker` for training or retraining.
- Never skip replay or anchors.

### Step 5 - Verify The Result

- Ask `diagnosis_agent` to inspect failures and edge cases.
- Check whether the result changed the expected path.
- Confirm the output is explainable.

### Step 6 - Audit The Outcome

- Ask `observability_agent` to verify the trace.
- Check:
  - anchors preserved
  - versions stored
  - replay available
  - no hidden state transitions

### Step 7 - Decide Whether To Ship

- Ask `forecast_agent` for risk.
- Ask `decision_agent` for the smallest safe next step.
- If the answer is unclear, split the task and repeat.

### Copy-Paste Template

Use this template when starting a new ML task:

```text
Task: [one sentence]
Anchor: [incident_id | scenario_id | forecast_id | policy_id | replay_id]
Goal: [what should the model or analysis produce]
Constraints:
- keep anchors
- keep replay
- keep versioning
- do not widen scope

Agent order:
1. observability_agent
2. forecast_agent or decision_agent
3. diagnosis_agent
4. marl_shadow_worker or marl_train_worker if needed

Expected result:
- [what should be returned]
```

## Incident Task Checklist

Use this for incident detail, topology, or operator-flow work.

### Step 1 - Define The Incident Anchor

- Pick one incident ID.
- State the operator goal in one sentence.
- Identify the related objects:
  - servers
  - applications
  - events
  - correlations

### Step 2 - Confirm Relationships

- Ask `observability_agent` or `diagnosis_agent` to check the linked entities.
- Confirm the detail view is anchored and projection-driven.

### Step 3 - Define The Path

- Ask `decision_agent` for the safest navigation path.
- Ask `execution_agent` to implement only that path.

### Step 4 - Verify The View

- Ask `diagnosis_agent` to check for broken links or missing data.
- Ask `observability_agent` to verify traceability and replay.

### Step 5 - Audit The Result

- Confirm the incident view can move:
  - incident -> infrastructure
  - infrastructure -> incidents
- Confirm no raw backend state leaks into the UI.

### Copy-Paste Template

```text
Task: [one incident-related change]
Anchor: [incident_id]
Goal: [what the incident view or flow must show]
Constraints:
- keep anchors
- keep topology links
- keep replay
- do not widen scope

Agent order:
1. observability_agent
2. diagnosis_agent
3. decision_agent
4. execution_agent

Expected result:
- [what should change in the incident path]
```

## Forecasting Task Checklist

Use this for forecast, scenario, or comparison work.

### Step 1 - Pick The Forecast Anchor

- Choose one incident or scenario anchor.
- Define what is being compared:
  - baseline
  - scenario
  - replay

### Step 2 - Review The Inputs

- Ask `observability_agent` to verify the signal quality.
- Ask `diagnosis_agent` to identify missing or noisy features.

### Step 3 - Predict The Outcome

- Ask `forecast_agent` for the likely impact and confidence.
- Ask `decision_agent` if the result should become a recommendation.

### Step 4 - Check The Comparison

- Confirm the baseline-vs-scenario gap is visible.
- Confirm the run is anchored and replayable.

### Step 5 - Audit The Forecast

- Ask `observability_agent` to verify the trace and versioning.
- Ask `forecast_agent` to estimate whether the output is safe to use.

### Copy-Paste Template

```text
Task: [one forecast-related change]
Anchor: [incident_id | scenario_id | predictive_run_id]
Goal: [what the forecast must compare or predict]
Constraints:
- keep anchors
- keep baseline comparison
- keep replay
- keep versioning

Agent order:
1. observability_agent
2. forecast_agent
3. diagnosis_agent
4. decision_agent

Expected result:
- [what should be forecasted or compared]
```

## Replay / Audit Task Checklist

Use this for replay, audit trail, or dead-letter work.

### Step 1 - Pick The Replay Anchor

- Choose one job, run, or predictive run ID.
- Decide whether the task is:
  - replay
  - audit
  - dead letter
  - timeline review

### Step 2 - Trace The Chain

- Ask `observability_agent` to trace command -> job -> worker -> result -> projection.
- Ask `diagnosis_agent` to find where the chain broke.

### Step 3 - Verify Replayability

- Confirm stored versions and hashes exist.
- Confirm the replay path can reopen the same state.

### Step 4 - Decide Recovery

- Ask `decision_agent` whether to replay, retry, or quarantine.
- Ask `execution_agent` only if a controlled action is required.

### Step 5 - Audit The Outcome

- Confirm dead letters are visible.
- Confirm the audit narrative is readable.
- Confirm no hidden state transitions exist.

### Copy-Paste Template

```text
Task: [one replay or audit change]
Anchor: [job_id | analysis_id | predictive_run_id | dead_letter_id]
Goal: [what should be inspectable or replayable]
Constraints:
- keep anchors
- keep hashes
- keep versions
- do not hide failures

Agent order:
1. observability_agent
2. diagnosis_agent
3. decision_agent
4. execution_agent if recovery is needed

Expected result:
- [what should be recoverable or auditable]
```

## UI Task Checklist

Use this for page, component, or dashboard changes.

### Step 1 - Pick The Screen

- Name one page or component.
- State the operator question the UI must answer.

### Step 2 - Define The Primary Action

- Ask `decision_agent` for the smallest safe UI shape.
- Ask `forecast_agent` if the UI shows risk, confidence, or comparison.

### Step 3 - Implement The View

- Ask `execution_agent` to implement only the target screen or component.
- Keep data flow projection-driven.

### Step 4 - Check Usability

- Ask `diagnosis_agent` to test navigation, state, and edge cases.
- Ask `observability_agent` to check whether the UI stays traceable.

### Step 5 - Audit The Surface

- Confirm the UI is small, focused, and not duplicating another control path.
- Confirm the screen can be reached from the expected workflow.

### Copy-Paste Template

```text
Task: [one UI change]
Screen: [page or component]
Operator question: [what the UI should answer]
Constraints:
- keep projection-driven data
- keep anchors
- keep audit visibility
- do not duplicate another control surface

Agent order:
1. decision_agent
2. forecast_agent
3. execution_agent
4. diagnosis_agent

Expected result:
- [what the user should see or be able to do]
```

## Chapter 24 Checklist

Use this for chaos-aware predictive engine and scenario simulation work.

### Step 1 - Define The Predictive Anchor

- Pick one incident, scenario, or predictive run anchor.
- State the business question:
  - what happens next?
  - what if we change X?
  - what is the impact if we do nothing?

### Step 2 - Review The Signal And Topology

- Ask `observability_agent` to verify the input quality.
- Ask `diagnosis_agent` to identify missing or misleading features.
- Confirm the topology and scenario state are anchored.

### Step 3 - Choose The Predictive Method

- Use MCMC when you need scenario exploration or uncertainty sampling.
- Use LSTM when you need time-series prediction or sequential behavior.
- Use what-if simulation when you need intervention comparison.
- Use the scenario builder when operators need a natural-language input path.

### Step 3b - Build The Feature Set

- Start from incident schema and topology context.
- Include the fields that shape system evolution:
  - priority
  - impact
  - urgency
  - server
  - application
  - timestamps
  - correlation_id
  - entropy score
  - chaos score
- Derive a compact feature vector:
  - incident rate
  - mean resolution time
  - entropy
  - chaos
  - reopen rate
  - dependency degree
  - event density
- Prefer system-state features over raw ticket-only features.

### Step 3c - Model Families

- Markov chain:
  - use for state transitions and near-term stability
  - answer: what state comes next?
- Monte Carlo:
  - use for uncertainty and scenario sampling
  - answer: how likely is each outcome?
- LSTM:
  - use for time-series trend prediction
  - answer: what happens over the next window?
- Chaos model:
  - use for instability and divergence detection
  - answer: is the system converging or becoming unstable?

### Step 3d - Scenario Simulation

- Simulate the operator action on a modified context.
- Compare baseline vs scenario after the action is applied.
- Keep the simulation replayable and tied to the same anchors.
- Rank the actions by impact reduction, risk, and confidence.

### Step 3e - Business Impact

- Estimate operational and business impact together.
- Include:
  - downtime cost
  - SLA breach risk
  - user impact
  - revenue impact
- Keep the business estimate visible in the advisory output.

### Step 4 - Compare Baseline And Scenario

- Ask `forecast_agent` to compare baseline against the candidate scenario.
- Ask `decision_agent` if the result should become a recommendation.
- Keep the run replayable and versioned.

### Step 5 - Evaluate Business Impact

- Ask `forecast_agent` for the operational impact.
- Ask `observability_agent` to verify the trace and audit path.
- Confirm the output is readable by operators.

### Step 5b - Traceability And Events

- Bind every prediction to:
  - `incident_id`
  - `scenario_id`
  - `prediction_id`
  - `execution_id`
- Emit lifecycle events such as:
  - `PredictionStarted`
  - `PredictionCompleted`
  - `ScenarioSimulated`
  - `AdvisoryUpdated`
- Keep the event chain append-only and replayable.

### Step 5c - Scenario Builder UI

- Provide a dedicated builder page for operators.
- Show:
  - scenario input panel
  - graph visualization
  - prediction panel
  - simulation results panel
  - advisory panel
- Keep the user flow simple:
  - define scenario
  - run simulation
  - compare results
  - apply decision

### Step 6 - Optimize Mode Gate

- Use optimize mode when:
  - the signal is clean
  - the scenario is anchored
  - the forecast is stable enough to compare
  - the output is improving decision quality
- Stay in optimize mode when the agents are producing:
  - clearer comparisons
  - lower ambiguity
  - better replayability
  - higher operator trust
- Exit optimize mode when:
  - the inputs are noisy
  - the scenario is unstable
  - the forecast is not explainable
  - the change adds confusion or coupling

### Step 7 - High Value Analysis Gate

- Continue only if the analysis adds visible value:
  - better forecast accuracy
  - better scenario separation
  - clearer operator recommendation
  - stronger replay and auditability
- Stop or split the work if the output is just more complexity.

### Step 8 - Common Failure Audit

- Do not use only LSTM for the whole answer.
  - If the result depends only on sequence prediction, you lose causality.
- Do not skip simulation.
  - If there is no what-if path, there is no decision support.
- Do not skip graph propagation.
  - If topology is missing, the model cannot explain spread or blast radius.
- Do not skip entropy or chaos.
  - If stability signals are missing, the model cannot explain regime changes.

- Before accepting the result, confirm:
  - a causality source exists
  - a simulation source exists
  - a graph or propagation source exists
  - an entropy or chaos source exists

### Step 9 - Final Chapter 24 Audit Gate

- The analysis is valid only if it combines:
  - prediction
  - simulation
  - topology or propagation
  - entropy or chaos
- If any one of those is missing, split the work and add the missing layer first.

### Copy-Paste Template

```text
Task: [one predictive or simulation change]
Anchor: [incident_id | scenario_id | predictive_run_id]
Goal: [what should be predicted or simulated]
Method: [MCMC | LSTM | what-if simulation | scenario builder]
Feature set: [incident features, topology features, entropy, chaos, time window]
Constraints:
- keep anchors
- keep replay
- keep versions
- keep operator readability
- do not widen scope

Agent order:
1. observability_agent
2. diagnosis_agent
3. forecast_agent
4. decision_agent

Expected result:
- [what should be predicted, simulated, or compared]
```

### Optimize Mode And High-Value Analysis

Use optimize mode only when the task is already anchored and the agents are improving decision quality instead of adding noise.

Optimize mode signals:
- the scenario is narrow and replayable
- the inputs are stable enough to compare
- the forecast is getting clearer, not more complex
- the operator can understand the result faster than before
- the replay path still works after each change

High-value analysis signals:
- better baseline-vs-scenario separation
- higher confidence with less ambiguity
- clearer operator recommendation
- stronger replay and auditability
- fewer duplicate or competing outputs

Exit optimize mode when:
- the analysis adds more branches than clarity
- the signal becomes noisy or unstable
- the output is hard to explain
- the work starts widening scope instead of sharpening it

Short gate:
- stay in optimize mode if it helps the operator decide faster and safer
- stop if it only makes the model or UI more complicated

## Chapter 25 Checklist

Use this for autonomous AI agent and execution-layer work.

### Step 1 - Define The Action Anchor

- Pick one incident, advisory, or approved action anchor.
- State the exact action outcome:
  - restart service
  - scale infrastructure
  - clear queue
  - fail over

### Step 2 - Select The Agent

- Use a standardized agent interface.
- Confirm the agent can:
  - inspect the context
  - produce a plan
  - execute the plan
  - verify the result
- Keep the agent role-specific and deterministic.

### Step 3 - Plan Before Execution

- Ask the agent for a minimal plan.
- Map the advisory to one execution path.
- Reject plans that are unclear or too broad.

### Step 4 - Safety And Policy Gate

- Evaluate risk before any action.
- Require human approval for high-risk actions.
- Enforce policy by environment and action type.
- Do not execute if policy validation fails.

### Step 5 - Execute And Verify

- Execute the approved plan.
- Verify the result before calling it successful.
- Trigger rollback if verification fails.
- Log the execution with anchors and timestamps.

### Step 6 - Feedback Loop

- Feed the execution result back into:
  - observability
  - diagnosis
  - forecasting
  - advisory ranking
- Keep the action auditable and replayable.

### Common Failure Audit

- Do not allow random scripts.
- Do not skip approval for high-risk actions.
- Do not skip verification after execution.
- Do not bypass policy.
- Do not lose the trace from advisory to action.

### Copy-Paste Template

```text
Task: [one autonomous execution change]
Anchor: [incident_id | advisory_id | action_id]
Goal: [what must be remediated]
Action: [restart_service | scale_infra | clear_queue | failover]
Constraints:
- keep anchors
- keep approval
- keep verification
- keep rollback
- keep policy validation

Agent order:
1. observability_agent
2. diagnosis_agent
3. decision_agent
4. execution_agent
5. forecast_agent if risk needs re-check

Expected result:
- [what should be executed and verified]
```

## Chapter 26 Checklist

Use this for full system integration and production hardening.

### Step 1 - Confirm The Final System Shape

- Verify the flow is:
  - frontend
  - BFF / API gateway
  - backend services
  - analytics and prediction services
  - runtime queues and workers
  - agent execution and remediation
  - cloud / infra APIs
  - PostgreSQL, event store, and metrics

- Confirm the platform is being treated as an autonomous SRE system, not just an app deployment.

### Step 2 - Confirm The Production Topology

- Verify the deployment layers are present:
  - reverse proxy / TLS
  - frontend container
  - API gateway
  - backend service cluster
  - runtime layer
  - data layer
  - observability stack

- Confirm the production shape supports:
  - backend services cluster
  - runtime layer with queue/workers
  - data layer with PostgreSQL and object storage
  - observability stack with Prometheus and Grafana

### Step 3 - Enforce CI/CD Gates

- Require:
  - unit tests
  - schema validation
  - linting
  - type checking
  - build success
  - security scan success

- The release gate should fail closed if any of those checks are missing.

### Step 4 - Verify Observability

- Confirm:
  - Prometheus metrics exist
  - Grafana dashboards exist
  - trace fields include `trace_id`, `span_id`, `correlation_id`, `incident_id`, and `execution_id`
  - trace fields are present and preserved into worker/event payloads
  - incidents, predictions, and agents are observable

- Required dashboards:
  - Incident Flow Dashboard
  - Prediction Accuracy Dashboard
  - Agent Execution Dashboard
  - System Health Dashboard

### Step 5 - Harden Security

- Confirm:
  - authentication is JWT / OIDC-backed and short-lived
  - refresh-token or equivalent session renewal is available when needed
  - RBAC is enforced
  - secrets are not in code
  - rate limiting and schema validation are active

- Confirm role gates map to:
  - `admin` -> execute_agent, approve_high_risk
  - `operator` -> run_analysis
  - `viewer` -> read_only

### Step 6 - Enforce Agent Safety

- Confirm:
  - high-risk actions require approval
  - rollback is available where supported
  - execution timeouts exist
  - idempotency is preserved

### Step 7 - Test Chaos And Recovery

- Validate:
  - worker failure recovery
  - database failure handling
  - latency injection
  - message loss handling
  - false alert handling
  - deterministic chaos regression is covered by CI

- Expected recovery outcome:
  - system recovers
  - queue reprocesses
  - no data loss

### Step 8 - Check Performance And Scale

- Confirm:
  - the database has useful indexes
  - large tables are partitioned where needed
  - queue backlog is monitored
  - workers can scale horizontally

- Track:
  - p95 latency
  - queue backlog
  - CPU usage
  - memory usage

### Step 9 - Validate Multi-Tenant Isolation

- Confirm:
  - `tenant_id` is enforced
  - environment boundaries exist
  - queries are scoped
  - cross-tenant bleed is impossible

- Confirm the enforced query pattern is:
  - `SELECT * FROM incidents WHERE tenant_id = :tenant`

### Step 10 - Final Quality Gate

- Before release, confirm:
  - API contract validation passes
  - event schema validation passes
  - load testing passes
  - chaos testing passes
  - security scan passes
  - audit trail is verified

- Release only when the platform is demonstrably ready to operate as an autonomous SRE platform.

### Common Failure Audit

- Do not deploy without tests.
- Do not deploy without audit.
- Do not deploy without rollback and verification.
- Do not deploy with secrets in code.
- Do not deploy with missing tenant isolation.
- Do not deploy with trace IDs lost at the worker or event-store boundary.
- Do not trust caller-supplied roles when JWT auth is enabled.

### Copy-Paste Template

```text
Task: [one production-hardening change]
Anchor: [release_id | environment | tenant_id]
Goal: [what must be hardened or verified]
Constraints:
- keep contracts
- keep audit
- keep rollback
- keep tenant isolation
- keep observability

Agent order:
1. observability_agent
2. diagnosis_agent
3. decision_agent
4. execution_agent
5. forecast_agent

Expected result:
- [what should be proven ready for production]
```

## Chapter 27 Checklist

Use this for advanced AI behavior: RL, adaptive policies, swarm coordination, and orchestration.

### Step 1 - Define The Learning Problem

- Treat each incident as an environment.
- Define the state:
  - incident priority
  - entropy
  - chaos score
  - system load
  - active incidents
  - topology snapshot
- Define the actions:
  - restart_service
  - scale_up
  - failover
  - do_nothing

### Step 2 - Define The Reward

- Make the reward reflect:
  - downtime reduction
  - cost control
  - SLA protection
  - stability gain
- Keep the reward explicit and auditable.

### Step 3 - Combine Rules, ML, And RL

- Do not trust any single policy source.
- Combine:
  - rule-based safety
  - ML prediction
  - RL adaptation
- The final action must stay constrained by policy.

### Step 4 - Add Swarm Coordination

- Use multiple agents when the decision needs collaboration.
- Confirm the swarm has clear roles:
  - detector
  - planner
  - executor
  - validator
- Require consensus before action.

### Step 5 - Add Orchestration

- Let the orchestrator choose:
  - which agent runs
  - when it runs
  - with what priority
- Use fast path for P1-class incidents.
- Use swarm mode when chaos is high.

### Step 6 - Close The Learning Loop

- After execution, store:
  - action taken
  - outcome
  - time to resolution
  - cost
  - stability change
- Feed the outcome back into the policy layer.

### Step 7 - Keep Human Control

- Support:
  - fully automatic mode
  - approval-required mode
  - advisory-only mode
- Always explain:
  - why the action was chosen
  - what alternatives were available
  - what outcome is expected

### Step 8 - Use The Digital Twin

- Test actions in simulation before applying them.
- Use the twin to:
  - train safely
  - compare alternatives
  - validate failure handling

### Common Failure Audit

- Do not let RL replace rules.
- Do not let swarm coordination become noisy or unbounded.
- Do not skip human approval for risky actions.
- Do not learn from outcomes without anchors.
- Do not add adaptive policies that cannot be explained.

### Copy-Paste Template

```text
Task: [one advanced AI change]
Anchor: [incident_id | scenario_id | policy_id | replay_id]
Goal: [what the RL / swarm / orchestration layer must improve]
Constraints:
- keep rules
- keep audit
- keep replay
- keep approval for high risk
- keep explainability

Agent order:
1. observability_agent
2. diagnosis_agent
3. decision_agent
4. execution_agent
5. forecast_agent

Expected result:
- [what should improve or be validated]
```

## Chapter 27 Implementation Checklist

Use this only after Chapters 24 to 26 are stable.

### Phase 1 - Contracts First

Files to change:
- `platform_api/app/domain/autonomy/`
- `platform_api/app/schemas/autonomy.py`
- `platform_api/app/schemas/autonomy_ml.py`
- `platform_api/app/models/autonomy_policy_tuning.py`
- `platform_api/app/models/marl_policy_version.py`
- `platform_api/app/models/marl_training_run.py`
- `platform_api/app/models/marl_episode.py`

Work to do:
- define the RL state, action, and reward contract
- make policy versions explicit and replayable
- add episode and outcome storage
- keep the contract small and auditable

Audit gates:
- Is the state explicit and anchored?
- Is the action space bounded?
- Is the reward function explainable?
- Can a policy version be replayed?

### Phase 2 - Shadow Mode Only

Files to change:
- `platform_api/app/marl/`
- `platform_api/app/services/marl_service.py`
- `platform_api/app/runtime/autonomy/`
- `platform_api/app/tests/`

Work to do:
- run RL and adaptive policy selection in shadow mode only
- compare RL, rule-based, and ML paths
- store outcomes, deltas, and policy decisions
- do not execute production actions

Audit gates:
- Is the shadow path isolated from production execution?
- Are outcomes stored with anchors?
- Can the RL result be compared to the rule-based path?

### Phase 3 - Human Control And Safety

Files to change:
- `platform_api/app/services/policy_gateway.py`
- `platform_api/app/runtime/autonomy/`
- `platform_api/app/api/routers/agent_actions.py`
- `frontend/src/pages/ActionCenterPage.tsx`

Work to do:
- enforce approval for risky actions
- keep rollback available where supported
- show alternatives and explanations in the UI

Audit gates:
- Does high risk still require approval?
- Is rollback preserved?
- Is the chosen action explainable?

### Phase 4 - Swarm And Orchestration

Files to change:
- `platform_api/app/agents/`
- `platform_api/app/runtime/coordination/`
- `platform_api/app/runtime/workers/`
- `platform_api/app/services/orchestration_service.py`

Work to do:
- add detector, planner, executor, and validator roles only after shadow mode is safe
- let the orchestrator choose which agent runs and when
- keep consensus bounded and auditable

Audit gates:
- Is swarm coordination bounded?
- Does orchestration preserve policy enforcement?
- Can each agent role be audited independently?

### Phase 5 - Tests Before UI

Files to change:
- `platform_api/tests/test_marl_*.py`
- `platform_api/tests/test_autonomy_*.py`
- `platform_api/tests/test_orchestration_*.py`

Work to do:
- verify policy selection
- verify consensus behavior
- verify approval gates
- verify replayability and anchors

Audit gates:
- Do the tests prove the learning loop is safe?
- Do they prove the system still replays correctly?

### Phase 6 - UI And Docs

Files to change:
- `frontend/src/pages/ActionCenterPage.tsx`
- `frontend/src/components/reports/AgentCoordinationCard.tsx`
- `docs/architecture/plan-and-audit.md`

Work to do:
- surface RL / swarm status clearly
- show why a policy was chosen
- document the learning loop and safety gates

Audit gates:
- Does the UI explain the action?
- Can operators still keep the system in advisory mode?
- Do the docs match the code?

### Done Criteria

- RL and adaptive policies remain shadow-first until proven safe
- rules remain the safety boundary
- every learning step is anchored and replayable
- no new autonomous execution path ships without audit and approval

## How To Put Them To Work

Use them in this order for a development task:

1. Architect first.
   - Ask for the implementation plan, boundaries, and risk notes.
2. Programmer second.
   - Ask for the concrete code change, scoped to one feature or bug.
3. Debugger third.
   - Ask for regressions, edge cases, and contract breaks.
4. Analyst fourth.
   - Ask for observability, replay, and user-flow impact.
5. Forecaster fifth.
   - Ask whether the change increases complexity, coupling, or operational risk.

## Good Task Shape

Keep each task small and explicit:
- one page
- one API
- one workflow
- one regression
- one migration

Good example:
- "Architect the forecast replay detail view."
- "Implement the replay route and card actions."
- "Check that the replay path preserves anchors."
- "Verify the UI still round-trips through audit replay."
- "Estimate whether this adds operator confusion."

## Message Flow

The coordination loop is:

`observability -> diagnosis -> forecast -> decision -> execution`

In practice:
- observability produces the signal
- diagnosis explains the failure
- forecast estimates risk
- decision chooses the plan
- execution performs the action

## What To Ask Each Role

Architect:
- What is the smallest safe design?
- What are the contracts and boundaries?
- What should not change?

Programmer:
- What files need to change?
- What is the minimal implementation?
- What should remain untouched?

Debugger:
- What breaks first?
- What regressions or edge cases exist?
- What should be tested or replayed?

Analyst:
- What should we observe after the change?
- What should appear in audit or replay?
- What indicates the UI or runtime is drifting?

Forecaster:
- What is the likely operational impact?
- Does this increase cognitive load?
- Is the change safe to ship now?

## When To Use The Stack

Use the agents when a task has:
- architectural tradeoffs
- backend/frontend contract changes
- replay or audit implications
- coordination across multiple pages or services
- uncertainty about safety or rollout risk

## When Not To Use The Stack

Do not use the full coordination loop for:
- trivial copy changes
- simple one-line fixes
- pure formatting work
- obvious refactors with no behavioral impact

## Operating Rule

Keep the team small and focused.
Five roles is enough for most development work:
- architect
- programmer
- debugger
- analyst
- forecaster

If you add more roles, coordination cost usually rises faster than quality.

## Current Truth

This repo already has:
- a live agent message bus
- persisted agent memory
- persisted agent heartbeats
- a coordination dashboard in the UI
- autonomy and MARL paths for broader decision support

So the agents are not hypothetical.
They are already present and can be used during development.

The agent roles currently used in the dashboard are:
- architect
- programmer
- debugger
- analyst
- forecaster

## Chapter Execution Table

Use this table to follow the prescription step by step.

| Chapter | Agent Order | Implementation Target | Audit Questions | Done Criteria |
|---|---|---|---|---|
| 1. Internal Contract System | architect -> programmer -> debugger -> analyst -> forecaster | Domain objects, events, anchors, contracts | Are all objects anchored? Are events immutable? Are contracts versioned? | Every layer speaks the same contract and replay is possible |
| 2. Service-Runtime Maturity Layer | architect -> programmer -> debugger -> analyst -> forecaster | Async queues, workers, retries, dead letters, async APIs | Are jobs partitioned? Are retries bounded? Are dead letters visible? | Long-running work is async, safe, and observable |
| 3. Incident Detail Enrichment | architect -> programmer -> debugger -> analyst -> forecaster | Incident detail, related servers/apps/events, topology drilldown | Does incident detail show all relationships? Can navigation go both ways? | Incident is the central operator anchor |
| 4. Analytics / ML Analysis Layer | architect -> programmer -> debugger -> analyst -> forecaster | Correlation, entropy, graph intelligence, forecasting, advisories | Are scores explainable? Are model versions stored? Are anchors preserved? | Analytics is interpretable and traceable |
| 5. Observability / Audit / Replay Layer | architect -> programmer -> debugger -> analyst -> forecaster | Metrics, logs, traces, audit, dead letters, replay records | Can we trace command -> job -> worker -> result? Can replay reconstruct a run? | Every important action is auditable and replayable |
| 6. UI Control Surface / Operator Workflow Layer | architect -> programmer -> debugger -> analyst -> forecaster | Decision cards, simulation-first workflow, live event stream | Does UI answer what, why, and what next? Is risk visible? | Operators have a clear decision surface |
| 7. Chaos-Aware Predictive Engine + Scenario Simulation | architect -> programmer -> debugger -> analyst -> forecaster | Baseline vs scenario, simulation, ranking, advisory synthesis | Is the predictive run anchored? Are scenarios replayable? | Predictive control is incident-scoped and reusable |
| 8. Predictive Replay + Audit Refinement | architect -> programmer -> debugger -> analyst -> forecaster | Replay history, run detail, audit jump links, compact timeline | Can a stored forecast be reopened? Can audit jump back cleanly? | Replay is a first-class inspection path |
| 9. Surface Simplification | architect -> programmer -> debugger -> analyst -> forecaster | Sidebar pruning, grouping, duplicate surface reduction | Does the main nav stay focused? Are direct routes preserved? | The trust surface is smaller and sharper |
| 24. Chaos-Aware Predictive Engine + Scenario Simulation | architect -> programmer -> debugger -> analyst -> forecaster | MCMC, LSTM, Monte Carlo, chaos model, scenario builder, business impact forecasting | Is the feature set anchored? Is the scenario explainable? Does the compare path stay replayable? | Predictive analysis adds clear operator value and supports safe decision-making |
| 25. Autonomous AI Agents + Execution Layer | observability_agent -> diagnosis_agent -> decision_agent -> execution_agent -> forecast_agent | Agent interface, approval engine, risk evaluator, policy engine, execution pipeline, rollback | Is the plan minimal? Is policy validated? Is verification mandatory? | Remediation is safe, auditable, and reversible |
| 26. Full System Integration + Production Hardening | observability_agent -> diagnosis_agent -> decision_agent -> execution_agent -> forecast_agent | CI/CD gates, observability, security, chaos engineering, performance, tenant isolation | Are tests passing? Is audit verified? Is rollback available? Is tenant isolation enforced? | The platform is production-ready and operationally hardened |
| 27. Advanced AI: RL + Adaptive Policies + Swarm + Orchestration | observability_agent -> diagnosis_agent -> decision_agent -> execution_agent -> forecast_agent | RL learning loop, adaptive policy engine, swarm coordination, orchestration, digital twin, human-in-the-loop modes | Is the learning problem explicit? Are rules still enforced? Is the outcome explainable and replayable? | Adaptive behavior improves safely without losing auditability or operator control |

## How To Use The Table

For each chapter:
1. Pick one row only.
2. Use the agent order listed in that row.
3. Keep the implementation target narrow.
4. Answer the audit questions before moving on.
5. Stop if the done criteria are not met.

## Rule Of Thumb

If a change does not clearly fit one chapter, it is probably too big.
Split it before implementation.
