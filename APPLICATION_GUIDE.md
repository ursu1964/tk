# Ticket Analytics Platform User Guide

This guide explains how to use the application end to end, what each page is for, and how to work with ticket scenarios.

## 1. What This App Is

The application is a local-first incident analytics and operator control workspace. It is built to help you:

- inspect a ticket
- ask questions in natural language
- review related servers, applications, events, and SLA status
- test a response in simulation
- move from analysis to action safely

The main idea is:

- `Incident Analysis` tells you what is happening on one ticket
- `Analysis Builder` helps you reason with topology and graph context
- `Advisory` shows recommended actions and simulation results
- `Action Center` is where you approve, reject, or execute actions
- `System Stability` shows health and the tickets behind it
- `Events` and `Audit & Replay` give you event lineage and history

## Where The Tickets Come From

The incident tickets shown in the app are loaded from the backend incident API. In the UI, the main place to choose tickets for analysis is:

- `Incident Analysis` page, where the `Ticket Queue` shows the available tickets
- `System Stability` page, where `Database Tickets` can jump you into analysis

You can also open a ticket directly from a link if you already know the ID:

- `#/incident-analysis?incidentId=<sys_id>`
- `#/incidents/<sys_id>`

## How To Use The Platform

If you want the shortest path through the product, use this order:

1. Open `#/guide` to see the full platform walkthrough in one place.
2. Open `#/incidents` when you want to browse ticket numbers from the database.
3. Open `#/incident-analysis` when you want to inspect one ticket, ask questions, and choose the next action.
4. Open `#/action-center` when you want to approve, execute, or roll back a decision.
5. Open `#/forecasting` when you want to simulate what happens next.
6. Open `#/advisory` when you want a recommendation and a quick simulation before approval.
7. Open `#/stability` when you want to see the system health and jump into likely tickets.
8. Open `#/reporting` when you want to watch the agents, memory, approvals, and publishing flow.

## Quick Start For Non-Technical Users

Use this section if you want the app explained in very simple language. Each workflow below tells you:

- which page to open
- what the page is for
- one example of when to use it

### How To Think About The App

Think of the platform like a guided conversation:

1. First, the app tells you that something is happening.
2. Then it shows you which ticket or system area is involved.
3. Then it explains how the problem can spread.
4. Then it shows what may happen next.
5. Then it gives you a safe recommendation.
6. Finally, a human decides what to do.

That is the whole flow in plain language.

### 1. Start Here: Overview

Open this page:

- `#/`

What this page does:

- shows the current state of the platform
- gives you the first hint that something needs attention
- is the easiest place to begin if you do not know where to start

Example scenario:

- you open the app in the morning and want to know whether the system is calm or busy
- if it looks busy, you go to `Incident Analysis`
- if it looks calm, you still may check `Reports` to see what the system learned

In plain language:

- this page is like the front desk of the platform
- it does not solve the issue by itself
- it tells you where the story starts

### 2. Read the Guide

Open this page:

- `#/guide`

What this page does:

- explains the app in one place
- gives you the shortest learning path
- helps you understand where to click next

Example scenario:

- you are new to the app and do not know the page names yet
- the guide shows the simple path: overview, ticket, graph, forecast, action

In plain language:

- this is the classroom version of the app
- if the main pages feel confusing, come back here first

### 3. Inspect One Ticket

Open this page:

- `#/incident-analysis`

What this page does:

- shows one incident in detail
- explains the ticket in plain language
- shows the related servers, applications, and events

Example scenario:

- a ticket says the database is slow
- you open the ticket and see that several applications depend on it
- you read the impact summary to understand whether the issue is small or widespread

In plain language:

- this is where the app stops being abstract and becomes practical
- one ticket can affect many systems, and this page helps you see that quickly

### 4. Look At The Graph

Open this page:

- `#/analysis-builder`

What this page does:

- shows how services are linked together
- helps you see which issue may spread to other services
- is the best page when one ticket seems to affect many things

Example scenario:

- one server is connected to several applications
- the graph shows that fixing the server may reduce pressure across the whole path

In plain language:

- the graph helps you understand the shape of the problem
- if many services share the same path, one change can help more than many small changes

### 5. Forecast What Happens Next

Open this page:

- `#/forecasting`

What this page does:

- shows what may happen if nothing changes
- compares a calm baseline with a riskier scenario
- helps you decide whether to act now or wait

Example scenario:

- the forecast says pressure is increasing
- that tells you the issue may grow if you do nothing
- you then move to `Action Center` or `Advisory`

In plain language:

- this page is about the future, not the past
- it helps you decide whether waiting is safe or whether early action is better

### 6. Get A Recommendation

Open this page:

- `#/advisory`

What this page does:

- gives you a suggested action
- shows a quick simulation of the effect
- helps you compare safer options before you approve anything

Example scenario:

- the advisory says to reduce blast radius first
- you use that as a safer starting point than taking a large risky action

In plain language:

- this page is like an assistant suggesting the safest next step
- it does not replace judgment, it supports it

### 7. Approve Or Reject An Action

Open this page:

- `#/action-center`

What this page does:

- lets a human approve or reject the recommended action
- shows the likely business effect
- keeps control in human hands

Example scenario:

- the app recommends a controlled restart
- you review the explanation and decide whether it is safe to approve

In plain language:

- this is the approval desk
- the system can recommend, but a person should still confirm the risky step

### 8. Check System Health

Open this page:

- `#/stability`

What this page does:

- shows whether the system is healthy, noisy, or under pressure
- helps you find the right ticket from a system health signal

Example scenario:

- stability looks worse than usual
- you click the linked ticket and jump directly into incident analysis

In plain language:

- this is the health monitor
- it helps you find a ticket even when you start from a system signal instead of a ticket number

### 9. Watch The Learning

Open this page:

- `#/reporting`

What this page does:

- shows what the agents are doing
- shows what actions were approved
- shows what the system learned from previous decisions

Example scenario:

- you want to know whether past actions actually helped
- the reporting page shows the learning loop and the recent outcome history

In plain language:

- this page tells you whether the platform is getting wiser
- it is especially useful after a few incidents have been handled

### 10. See The Data Behind The Story

Open these pages:

- `#/topology`
- `#/applications`
- `#/servers`
- `#/correlations`

What these pages do:

- `Topology` shows the dependency map
- `Applications` shows the effect on a business service
- `Servers` shows the effect on the host layer
- `Correlations` shows which signals appear connected

Example scenario:

- an incident may look small in the ticket, but the topology shows that it connects to many services
- that tells you the blast radius is wider than it first looked

In plain language:

- these pages are the evidence drawers behind the ticket
- they show why the platform thinks the way it does

### A Worked Example

Imagine the database becomes slow during business hours.

Here is what the platform does:

1. You open `#/stability` and see that pressure is rising.
2. You jump to `#/incident-analysis` and open the ticket linked to the slowdown.
3. The ticket page shows that several applications and events are related.
4. You open `#/analysis-builder` to see the dependency graph.
5. The graph shows the database at the center and several services around it.
6. You open `#/forecasting` to see whether the pressure is likely to grow.
7. The forecast says the trend is increasing, so waiting may make the issue worse.
8. You open `#/advisory` to compare safe actions.
9. The advisory recommends reducing blast radius first instead of taking a broad risky change.
10. You open `#/action-center` and decide whether to approve the recommendation.
11. After the action, you return to `#/reporting` to see whether the system learned from the outcome.

Why this example matters:

- it shows the full story from signal to decision
- it shows why graph and forecast pages matter
- it shows why the app asks a human to approve important actions

### Simple rule for non-technical users

If you remember only one thing, remember this:

1. Start with `Overview` or `System Stability`.
2. Open the ticket in `Incident Analysis`.
3. Use `Graph View` if you want dependencies.
4. Use `Forecasting` if you want to know what happens next.
5. Use `Advisory` and `Action Center` if you need to decide what to do.
6. Check `Reporting` afterward to see what the system learned.

### What To Look For On Each Page

- `Overview`: “Is something happening right now?”
- `Incident Analysis`: “What is this ticket, and what does it affect?”
- `Graph View`: “How can this spread?”
- `Forecasting`: “What happens if we wait?”
- `Advisory`: “What is the safer option?”
- `Action Center`: “Should a human approve this?”
- `Reporting`: “Did the system learn anything useful?”

### Chapter Playbook

Use this section when you want a short story version of each main chapter, told in the language of customer impact, tenant pressure, and service ownership.

#### Incident Intelligence Platform / Ticket Analytics

- What happened: the shared database slows down and several customer-facing teams open tickets for the same underlying issue.
- Why it matters: one hidden cause can create many symptoms, so the ticket list can look busier than the real root problem.
- What you should do: move from the ticket list into `Incident Analysis`, then into `Graph View`.
- Bottom line: the platform helps you turn a noisy ticket pile into one clear business story.

#### Command Center / Overview

- What happened: you open the page and notice the service is getting noisier before the support queue fully fills up.
- Why it matters: if you see pressure early, you have more time to act before the problem spreads to customers.
- What you should do: open `Incident Analysis` if you need a ticket, or `Reports` if you want the learning view.
- Bottom line: this is the quickest first look at whether the platform is calm or busy.

#### How To Use / Guide

- What happened: a new operator opens the app and wants to know where to start without guessing.
- Why it matters: a clear path prevents avoidable mistakes and makes the whole system easier to trust.
- What you should do: follow the route from overview to ticket, graph, forecast, and action.
- Bottom line: the guide teaches the flow before you start making decisions.

#### Incident Analysis / Triage

- What happened: one ticket says the database is slow, but the related apps and events show that the customer-facing path is wider than the title.
- Why it matters: the first line of a ticket can hide the real business impact, so you need the linked systems to see the whole picture.
- What you should do: review the related servers, applications, events, and ask a natural-language question.
- Bottom line: this page explains what the ticket means in human language and what it could affect.

#### Action Center / Remediate

- What happened: the analysis recommends a controlled restart and shows that rollback is available if needed.
- Why it matters: quick action can help, but the wrong move without a fallback can make the outage bigger and affect more customers.
- What you should do: compare the recommendation with the approval state and the execution logs.
- Bottom line: this is the human approval gate for real operational change.

#### Advisory / Recommend

- What happened: you are looking at two or three response options and want to know which one is safest for the business.
- Why it matters: the first idea is not always the one that reduces risk the most.
- What you should do: simulate the scenario and compare the result against the live observability signal.
- Bottom line: the advisory page helps you choose the safest useful option.

#### System Stability / Health

- What happened: the stability score starts to rise before the ticket queue becomes long.
- Why it matters: a rising trend is often more important than a single number at one point in time because it can mean customers will feel the issue soon.
- What you should do: open the linked ticket and inspect the incident details.
- Bottom line: stability tells you whether the platform is moving toward or away from recovery.

#### Analysis & Prediction / Graph View / Graphs

- What happened: one server sits in the middle of a shared dependency path, so the issue could spread through several services.
- Why it matters: the nearest ticket is not always the real source of the problem, especially when one path supports many customer flows.
- What you should do: inspect the selected anchor, the nodes, the edges, and the propagation path.
- Bottom line: the graph tells you where pressure may spread and where the best intervention might be.

#### Forecasting / Projection

- What happened: the forecast says the pressure trend is still climbing if nothing changes.
- Why it matters: the forecast is a warning that waiting may cost more later, both in support load and customer impact.
- What you should do: compare the baseline with the scenario and use the learning feedback.
- Bottom line: forecasting helps you act before the problem becomes more expensive.

#### Forecast Backtest / Validation

- What happened: you want to check whether the model has been accurate on past runs.
- Why it matters: a model can sound convincing and still be wrong when the business changes shape.
- What you should do: compare the backtest with the real result and look for regression.
- Bottom line: validation tells you whether the forecast should be trusted more or less.

#### Topology / Dependencies

- What happened: one application depends on a server that also hosts several other services.
- Why it matters: one machine or service can affect more than one business area at the same time.
- What you should do: inspect the ownership, customer-facing status, and dependency paths.
- Bottom line: topology shows where one fix can help many systems and where the blast radius is largest.

#### Correlations / Signals

- What happened: several alerts fire within minutes of each other.
- Why it matters: many alerts can be one problem wearing different masks, especially across tenant or service boundaries.
- What you should do: check whether the signals share a correlation id or a timing pattern.
- Bottom line: correlation helps you see clusters instead of isolated noise.

#### Experiment Compare / Compare

- What happened: you want to know whether a candidate model is better than the baseline.
- Why it matters: one good metric is not enough if the rest of the system gets worse.
- What you should do: compare the backtests side by side and read the regression summary.
- Bottom line: compare is the evidence page for choosing one approach over another.

#### RL Training / Learning

- What happened: you want the system to improve from past decisions.
- Why it matters: the system only gets better if it learns from earlier outcomes.
- What you should do: review the reward, success rate, and whether the policy is changing in the right direction.
- Bottom line: learning is how the system gets better over time, not how it handles one incident.

#### Lifecycle & Reporting

- What happened: you want to know whether the platform is getting wiser after several operations.
- Why it matters: short-term activity can hide a long-term problem.
- What you should do: review approvals, executions, outcomes, and the memory / feedback loop.
- Bottom line: lifecycle and reporting explain whether the platform is improving or just busy.

#### Operator Workflow / Playbook

- What happened: the same incident shape keeps returning and you need a repeatable response.
- Why it matters: repeating the same work by hand is slow and easy to get wrong.
- What you should do: read the playbook steps, then simulate before you act.
- Bottom line: the workflow page helps humans behave consistently under pressure.

#### Training Playbook / Enablement

- What happened: a new operator is learning the platform safely.
- Why it matters: people learn faster and make fewer mistakes when the practice path comes first.
- What you should do: use the guided practice flow before letting someone handle a live event.
- Bottom line: enablement makes the system usable by people, not just understandable by experts.

#### Certification / Readiness

- What happened: you need to know whether a person or process is ready for more responsibility.
- Why it matters: being confident is not the same as being ready.
- What you should do: check the pass/fail areas and see which skills still need work.
- Bottom line: certification is the readiness check before higher trust is granted.

#### Go-Live Gate / Approval

- What happened: a change is ready to go live, but you still need a final safety check.
- Why it matters: a last check can prevent a costly mistake.
- What you should do: review the evidence and make a clear yes/no decision.
- Bottom line: the gate prevents unsafe changes from going live too early.

#### Post-Go-Live Plan / Stabilize

- What happened: the change is live, and now the team needs to keep it steady.
- Why it matters: the real test often starts after launch.
- What you should do: follow the watch list and the stabilization plan.
- Bottom line: post-go-live is the aftercare phase that keeps a good change from becoming a new incident.

#### Evolution Roadmap / Future

- What happened: the team wants to decide what to improve next.
- Why it matters: the wrong next feature can add complexity without adding value.
- What you should do: review the roadmap, then choose the next improvement that adds real value.
- Bottom line: the roadmap is about disciplined growth, not feature sprawl.

### 1. Ticket flow

Use this when you already have a ticket or you want to pick one from the backlog.

1. Open `#/incidents`.
2. Read the ticket number, priority, and short description.
3. Click the ticket row.
4. If you want the full incident evidence, use `#/incident-analysis?incidentId=<sys_id>`.
5. Review servers, applications, events, SLA state, and correlation confidence.
6. Ask a natural-language question if you want a short operator answer.
7. If action is needed, send the ticket to `Action Center`.

### 2. Decision flow

Use this when you want to move from investigation to a controlled action.

1. Open `#/incident-analysis`.
2. Select the ticket that matters.
3. Read the evidence and the plain-English summary.
4. Choose `Send to Action Center`.
5. In `Action Center`, read the recommendation and approval state.
6. Approve, execute, or reject the action.
7. Watch the execution timeline and rollback panel.

### 3. Forecast flow

Use this when you want to see what may happen before you act.

1. Open `#/forecasting`.
2. Pick the incident anchor.
3. Choose a preset scenario or type a natural-language scenario.
4. Adjust steps and chaos intensity if needed.
5. Click `Run Predictive Comparison`.
6. Read the queue status while the job is running.
7. Read the plain-English forecast summary and compare it with the numbers.

### 4. Advisory flow

Use this when you want a recommendation plus a quick simulation.

1. Open `#/advisory`.
2. Read the live observability signal and the report recommendation.
3. Pick a scenario card.
4. Click `Simulate`.
5. Review the result and decide whether to approve or reject.

### 5. Stability flow

Use this when you want to start from system health instead of a ticket.

1. Open `#/stability`.
2. Read the entropy, volatility, instability, and trend.
3. Open `Database Tickets` if you want a ticket related to the signal.
4. Click `Analyze` to jump into `Incident Analysis`.

### 6. Agent flow

Use this when you want to see the automation layer working.

1. Open `#/reporting`.
2. Go to the `Multi-Agent Coordination` section.
3. Click `Load Agents` to see heartbeats, roles, and memory.
4. Click `Trigger Agents` to make them run.
5. Open `#/action-center` to see decision and execution traces.
6. Open `#/audit-replay` to see the historical event trail.

### 7. Agent cheat sheet

The platform has 5 main coordination roles and a few supporting agent classes behind the scenes.

#### Main coordination roles

| Agent | What it does | Where you see it |
|---|---|---|
| `architect` | Turns signals into a decision plan | `#/reporting`, `#/action-center` |
| `programmer` | Executes approved actions and records outcomes | `#/action-center` |
| `debugger` | Inspects failures and isolates likely causes | `#/incident-analysis` |
| `analyst` | Measures pressure, anomaly, and chaos | `#/reporting` |
| `forecaster` | Predicts near-term pressure and risk | `#/forecasting` |

#### Supporting agents

| Agent | What it does | When it runs |
|---|---|---|
| `observability_agent` | Produces pressure and chaos signals | When the coordinator handles new signals |
| `diagnosis_agent` | Builds the likely cause picture | During triage and incident analysis |
| `forecast_agent` | Generates short-term forecast output | During forecast and coordination flows |
| `decision_agent` | Chooses candidate actions | When the coordinator evaluates options |
| `execution_agent` | Carries out approved actions | After policy approval |
| `ssh_agent` | Runs remote control actions when needed | Only when remote execution is required |

#### Simple rule

- `Reports` shows the live coordination layer.
- `Incident Analysis` shows diagnosis and ticket context.
- `Forecasting` shows prediction.
- `Action Center` shows approval and execution.
- Supporting agents work behind the scenes to produce those results.

#### Agent lifecycle

```text
signal / tick
  -> ObservabilityAgent
  -> DiagnosisAgent
  -> ForecastAgent
  -> DecisionAgent
  -> ExecutionAgent
  -> outcome / memory / audit trail
```

What this means in practice:

- A signal or tick starts the chain.
- Observability measures pressure, chaos, and anomaly.
- Diagnosis looks for the likely cause and affected services.
- Forecasting estimates what happens next.
- Decision turns that into candidate actions.
- Execution carries out the approved or policy-safe action.
- The result is stored so the system can learn from it later.

## 2. How To Start The App

### Frontend only

```bash
cd /home/user/tk/frontend
rtk npm run dev
```

Open:

- `http://localhost:5173`

### Full stack

If you want the full application, the simplest start command is:

```bash
bash /home/user/tk/scripts/start_app.sh
```

That script bootstraps the data if needed, starts the web UI, and prints the URLs to open.

## 2.1 How To Load Tickets

If `Incident Analysis` shows `No incident data available`, the backend database is empty or the incident import has not run yet.

### Fastest way

Run the bootstrap script. It checks whether tickets already exist and only seeds the missing tables:

```bash
bash /home/user/tk/scripts/bootstrap_analysis.sh
```

What it does:

- runs Docker Compose from the repo root so it uses the correct environment file
- rebuilds and uses the backend container when Docker Compose is available
- copies the bundled sample CSVs into the backend container before seeding
- upgrades the database schema before touching the data
- creates the database tables if needed
- checks how many incidents, servers, applications, and events already exist
- imports only the empty tables
- skips tickets that already exist
- relinks event correlations after new data is added

After that, refresh:

- `#/incident-analysis`
- `#/stability`
- `#/incidents`

### Bigger demo dataset

If you want a larger synthetic dataset in the same database the web UI uses, run:

```bash
bash /home/user/tk/scripts/generate_incidents_for_app.sh 6000
```

Use that when you intentionally want synthetic demo rows in `Incident Analysis`, `Incidents`, and `System Stability`.

## 3. Main Pages

### Command Center

Route:

- `#/`

Use it for:

- high-level operational status
- current entropy and incident pressure
- recent events
- quick access to advisories
- a good starting point before you move into a specific ticket

### How To Use

Route:

- `#/guide`

Use it for:

- a unified start-to-finish walkthrough
- the quickest explanation of the main workflows
- links back into the pages you will actually use

### Page-by-page map

This section explains the pages one by one in simple language. Use it as a quick operator map when you want to know where to start and what each page is for.

#### Incident Intelligence Platform / Ticket Analytics

This is the overall product. It is the place where ticket data, system health, graph reasoning, forecasting, and action approval all come together.

What is studied:

- tickets
- pressure
- dependencies
- forecast changes
- approval outcomes

How to read it:

- if the ticket is isolated, the problem may be small
- if the pressure spreads across several pages, the issue is larger than one row in a table
- if the same result keeps appearing, the platform is telling the same story from different angles

Conclusion:

- the platform helps you move from “something is wrong” to “here is what it affects and what to do next”

What to expect:

- the ticket queue
- the graph view
- the forecast and advisory views
- the action and approval views
- the reporting and learning views

What it means:

- each page is part of the same story
- you start with a ticket or a system signal
- you move from understanding to prediction to decision
- the system keeps the result so it can learn later

#### Command Center / Overview

Route:

- `#/`

Use it when:

- you want the first high-level picture
- you want to see current pressure without opening a ticket
- you want to know whether the system feels calm or busy

What you will see:

- live event activity
- operational summary cards
- advisories and status notes

What is studied:

- current entropy
- live event pressure
- recent operational changes

How to read it:

- a rising pressure number means the system is becoming less predictable
- a calm dashboard means you can spend more time understanding before acting

Conclusion:

- this is the place to start when you want to know whether the platform is calm, stressed, or already in motion

Simple example:

- if the page shows rising pressure, you usually open `Incident Analysis` next
- if it looks calm, you may still open `Reports` to watch the learning loop

#### How To Use / Guide

Route:

- `#/guide`

Use it when:

- you are new to the app
- you want the shortest “start here, then do this” path
- you want the page list in one place

What it means:

- this is the training page
- it tells you where to click first
- it explains the pages in plain language

What is studied:

- the full journey from signal to action
- the page order
- the meaning of each workflow

Conclusion:

- use this page when you want the shortest path to understanding the whole product without learning the technical details first

#### Incident Analysis / Triage

Route:

- `#/incident-analysis`

Use it when:

- you want to inspect one ticket
- you want to read the related servers, applications, events, and SLA status
- you want a human-language explanation of what the ticket means

What you will see:

- ticket queue
- selected ticket details
- dependency narrative
- “what if solved / what if not solved” style impact text
- the natural-language question box

What is studied:

- ticket identity
- related servers and applications
- SLA pressure
- correlation confidence
- memory from similar past cases

How to read it:

- if the same systems show up again and again, they are probably part of the blast radius
- if the evidence says the ticket is linked to previous cases, you should trust the pattern, not just the latest row

Conclusion:

- this page tells you what the ticket means in business terms and what it may break if you ignore it

Simple example:

- pick a ticket from the queue
- read the summary
- ask: “What is most likely causing this?”
- read the answer and decide whether to move to Action Center

#### Action Center / Remediate

Route:

- `#/action-center`

Use it when:

- you already know what action you are considering
- you want to approve, reject, or execute a recommendation
- you want a safe control point before anything risky happens

What you will see:

- the recommended action
- the business impact
- approval state
- execution status
- rollback or follow-up information

What is studied:

- action risk
- human approval requirement
- business value
- execution result
- rollback safety

How to read it:

- a low-risk action may still need approval if it touches a critical service
- a high-value action is only useful if the result is safe enough to trust

Conclusion:

- this is the decision gate where a recommendation becomes a real operational move

Simple example:

- the ticket looks like a database issue
- Action Center recommends a safe restart or a smaller scope fix
- a human checks the recommendation and approves only if it is acceptable

#### Advisory / Recommend

Route:

- `#/advisory`

Use it when:

- you want a quick recommendation before you act
- you want a light simulation of what might happen
- you want to compare a few options without committing

What you will see:

- the top recommendation
- the simulation result
- the plain-English explanation of why it matters

What is studied:

- the best candidate actions
- the likely effect of each one
- which option reduces risk first

How to read it:

- the recommendation is not only about speed
- it is about choosing the option that gives the safest useful result

Conclusion:

- use this page when you want guidance before approval, especially if several actions look possible

Simple example:

- one recommendation says “reduce blast radius”
- another says “monitor and learn”
- Advisory helps you understand the safer path before you approve anything

#### System Stability / Health

Route:

- `#/stability`

Use it when:

- you want to start from system health, not from a ticket
- you want to see whether the platform feels stable, stressed, or noisy
- you want to jump from health into the most likely ticket

What you will see:

- stability numbers
- trend information
- tickets linked to the health signal

What is studied:

- entropy
- volatility
- instability trend
- ticket density

How to read it:

- a high instability score means the system is less stable and may need attention sooner
- a rising trend is often more important than one isolated spike

Conclusion:

- use this page to decide whether to investigate now or continue monitoring

Simple example:

- if the system feels unstable, open a linked ticket from this page
- that takes you into `Incident Analysis` with the right starting point

#### Analysis & Prediction / Graph View

Route:

- `#/analysis-builder`

Use it when:

- you want the dependency graph
- you want to see how one issue can spread to related services
- you want to reason about the ticket as a graph instead of a single row

What you will see:

- nodes
- edges
- peak chaos
- selected anchor ticket
- propagation path
- graph-based recommendations

What is studied:

- dependency shape
- central nodes
- propagation paths
- blast radius

How to read it:

- more edges usually means more ways for the issue to spread
- a hot center node means one change there can affect many other places

Conclusion:

- use the graph when the problem is not one ticket, but a chain of connected systems

How to read it:

- nodes are the things in the system
- edges are the links between them
- a denser graph means changes spread more easily
- the selected anchor is the ticket at the center of the analysis

Simple example:

- if a server is connected to many apps, one server problem can spread quickly
- the graph helps you find the best place to intervene first

#### Forecasting / Projection

Route:

- `#/forecasting`

Use it when:

- you want to see what might happen next
- you want to compare a baseline with a scenario
- you want to understand the likely business effect before action

What you will see:

- forecast trend
- peak and mean values
- confidence
- business impact
- learning feedback

What is studied:

- future pressure
- expected trend
- forecast confidence
- drift from the baseline

How to read it:

- if the forecast trend climbs, waiting may make the issue harder to contain
- if confidence is low, treat the result as a warning, not a final answer

Conclusion:

- this page tells you what is likely next, so you can act before the problem grows

Simple example:

- if the forecast trend is increasing, the system may be heading toward more pressure
- if the baseline is calmer than the scenario, the scenario is making the risk worse

#### Forecast Backtest / Validation

Use it when:

- you want to check whether the model’s predictions match past outcomes
- you want to validate whether the forecast is getting better over time

What is studied:

- prediction error
- missed spikes
- directional accuracy
- whether past runs were trustworthy

How to read it:

- if error is shrinking, the forecast is learning
- if missed spikes are high, the model may be too optimistic

Conclusion:

- this is the trust-check page for predictions

What it means:

- this is the “did the prediction hold up?” view
- it is useful when you care about trust and accuracy

#### Topology / Dependencies

Route:

- `#/topology`

Use it when:

- you want to see the system map
- you want to know which nodes are most critical
- you want to understand where the blast radius may grow

What you will see:

- critical nodes
- node ownership
- customer-facing status
- dependency paths
- learned interventions

What is studied:

- ownership
- shared infrastructure
- dependency chains
- customer-facing impact

How to read it:

- a node that supports many services is more important than one that only touches a single path
- customer-facing nodes deserve more caution because mistakes affect real users faster

Conclusion:

- topology tells you where the organization is most exposed and where a fix can help the most

How to read it:

- the top cards tell you where to look first
- the drilldown tells you what is linked to that node
- the graph shows how pressure may move through the system

Simple example:

- if one application sits on a server that also hosts several other apps, fixing only the app may not be enough
- the topology page shows that shared dependency risk clearly

#### Correlations / Signals

Use it when:

- you want to see which events, tickets, or signals seem related
- you want to understand whether the problem is isolated or part of a cluster

What is studied:

- event timing
- repeated signal patterns
- shared correlation ids
- signal clusters

How to read it:

- if several alerts line up at the same time, they may share one cause
- if one signal appears in many incidents, it is probably a common driver

Conclusion:

- this page helps you separate one noisy alert from a real cluster of related problems

What it means:

- this is the “why do these things seem connected?” view
- it is especially useful when several alerts arrive at once

#### Experiment Compare / Compare

Use it when:

- you want to compare two approaches
- you want to check which option looks safer or more effective

What is studied:

- baseline vs candidate
- metric changes
- regression risk
- model quality over time

How to read it:

- a better model is not just the one with the lowest number
- it is the one that improves the right metric without creating a new failure mode

Conclusion:

- use this page when you need evidence before choosing one model or strategy over another

What it means:

- this is the “option A versus option B” page
- it is useful when you are deciding between two remediation styles

#### RL Training / Learning

Use it when:

- you want the system to learn from past runs
- you want to train the policy or compare outcomes

What is studied:

- reward
- success rate
- decision quality
- improvement across runs

How to read it:

- if the reward improves, the policy is learning a better habit
- if the results are unstable, the system may still be exploring too much

Conclusion:

- this page is for learning from the past so the system can make better decisions next time

What it means:

- the system uses past feedback to improve
- this page is for learning, not immediate incident handling

#### Operator Workflow / Playbook

Use it when:

- you want a step-by-step runbook for an incident type
- you want the recommended operator path in one place

What is studied:

- the standard sequence of actions
- safety checks
- escalation points

How to read it:

- if the same steps keep working, they become the default playbook
- if a step repeatedly fails, the workflow needs revision

Conclusion:

- this is the “how we normally handle this” page

What it means:

- this is the playbook page
- it helps a human follow a repeatable process

#### Training Playbook / Enablement

Use it when:

- you are teaching a new user or operator
- you want a guided practice flow

What it means:

- this page is for onboarding and learning the workflow safely

What is studied:

- guided practice
- common mistakes
- safe repetition

Conclusion:

- use this page to teach the process before asking someone to use it on a real incident

#### Certification / Readiness

Use it when:

- you want to check whether the system or team is ready for a higher level of responsibility

What it means:

- this page shows readiness, not live control
- it helps decide whether to proceed or keep practicing

What is studied:

- readiness level
- skill coverage
- whether the operator or system is ready for higher responsibility

Conclusion:

- this page answers the question: are we ready yet?

#### Go-Live Gate / Approval

Use it when:

- you want to decide whether something is safe to move live
- you need a final approval checkpoint

What it means:

- this is the “human says yes or no” gate
- it should be used before any risky real-world action

What is studied:

- approval evidence
- release risk
- whether the change is safe enough to proceed

Conclusion:

- this page is the final check before something becomes live

#### Post-Go-Live Plan / Stabilize

Use it when:

- you already launched something and want to keep it stable
- you need a follow-up plan after go-live

What it means:

- this page focuses on stabilization, not discovery
- it is the aftercare page

What is studied:

- follow-up tasks
- watch points
- stabilization actions

Conclusion:

- use this page after launch to keep the new state safe and predictable

#### Evolution Roadmap / Future

Use it when:

- you want to see where the platform is heading
- you want to plan the next improvements

What it means:

- this is the future-planning view
- it is not a live incident page

What is studied:

- future capability gaps
- planned improvements
- long-term direction

Conclusion:

- use this page to understand where the platform is going next and why those changes matter

#### More Views

Some deployments may include more pages. Use the same mental model:

- start with the signal or ticket
- move into context and dependencies
- read the forecast or recommendation
- approve or reject with a human in the loop
- review the outcome afterward

### One simple end-to-end story

If you want to understand the whole app in one example, use this path:

1. Open `#/stability` to see that the system is getting noisy.
2. Open `#/incident-analysis` to inspect the most likely ticket.
3. Read the servers, applications, and events linked to that ticket.
4. Open `#/analysis-builder` if you want the dependency graph.
5. Open `#/forecasting` to see what may happen next.
6. Open `#/advisory` to compare safe recommendations.
7. Open `#/action-center` to approve or reject the action.
8. Return to `#/reporting` or `#/audit-replay` to see what the system learned.

### How the pages fit together

Think of the app as a staircase:

- `Overview` tells you something is happening
- `Triage` tells you what the ticket is
- `Graphs` tell you how it spreads
- `Forecasting` tells you what may happen next
- `Advisory` tells you the safe options
- `Action Center` lets a human decide
- `Reporting` shows what the system learned

### Incident Analysis

Route:

- `#/incident-analysis`

Use it for:

- selecting one or more tickets from the `Ticket Queue`
- asking a natural-language question about the selected ticket
- reviewing related servers, applications, events, and SLA state
- jumping to Action Center, Forecasting, or Analysis Builder

### Incident Detail

Route:

- `#/incidents/<incidentId>`

Use it for:

- the full record of one incident
- detailed metadata and decision panels
- related objects and execution context

### Action Center

Route:

- `#/action-center`

Use it for:

- choosing the action to take
- approving or rejecting a recommendation
- executing agent-driven remediation
- inspecting live runtime updates

### Advisory

Route:

- `#/advisory`

Use it for:

- reviewing recommended actions
- simulating a war-room scenario
- understanding what the values mean
- deciding whether to approve or reject a response

### System Stability

Route:

- `#/stability`

Use it for:

- seeing entropy, volatility, and instability
- checking the current stability trend
- opening database-related tickets from the stability view

### Analysis Builder

Route:

- `#/analysis-builder`

Use it for:

- graph-driven reasoning
- topology-based ticket analysis
- scenario simulation
- root-cause preview

### Events

Route:

- `#/events`

Use it for:

- event stream browsing
- event catalog inspection
- jumping from an event to a ticket or run when possible

### Audit & Replay

Route:

- `#/audit-replay`

Use it for:

- replaying event history
- reviewing dead letters
- tracing predictive runs and stored actions

## 4. How To Analyze A Ticket

### Option A: Use Incident Analysis

1. Open `#/incident-analysis`
2. Select one ticket from the queue
3. Review the summary cards
4. Read the related servers, applications, and events
5. Ask a natural-language question
6. Open Action Center if you want to act

### Option B: Open a Specific Ticket Directly

Use:

- `#/incident-analysis?incidentId=<sys_id>`

or:

- `#/incidents/<sys_id>`

### What the ticket queue means

The queue shows the incidents returned by the backend incident API. The first selected ticket becomes the primary ticket for analysis. You can select more than one ticket to keep them in a queue, but the primary one drives the detail panels and the ask box.

## 5. Natural-Language Questions

The app now includes an ask box on:

- `Incident Analysis`
- `Analysis Builder`

### Example questions

- What is causing this incident?
- What is the safest next action?
- What should I check first?
- Which node is most likely the root cause?
- Is this a database latency issue?

### What happens when you ask

The app sends the question together with the selected ticket and current context to the analysis backend. The answer panel then shows:

- the generated summary
- the selected action
- the analysis ID
- the system context used

## 6. Advisory Panel Workflow

The Advisory page combines three kinds of information:

- live observability values
- recommended actions from the report preview
- manual scenario presets

### What the badges mean

- `Live observability` means the values came from the observability API
- `Report recommendation` means the values came from the report preview API
- `Manual scenario` means the war-room card is a preset you can choose for testing

### How to use it

1. Pick a scenario card
2. Review the recommended action
3. Click `Simulate`
4. Check the simulation and policy test results
5. Approve or reject based on the evidence

## 7. System Stability Workflow

The stability page is not just charts. It also bridges you into tickets.

### What to look for

- entropy
- volatility
- instability
- latest pressure

### How to move from stability to tickets

1. Open `#/stability`
2. Scroll to `Database Tickets`
3. Click `Analyze` to open the incident analysis page
4. Click `Open ticket` to view the full incident record

## 8. Example Ticket Scenarios

### Scenario 1: Database latency spike

Use this when:

- the database is slow
- application latency rises
- related incidents cluster around one CI

Suggested prompt:

- What is causing this incident?

Suggested path:

1. Open `System Stability`
2. Jump into the database ticket
3. Ask the natural-language question
4. Open `Advisory` or `Action Center`

### Scenario 2: Silent degradation

Use this when:

- the system is getting worse slowly
- there is no single loud alert
- entropy trends upward over time

Suggested prompt:

- What is the safest next action?

Suggested path:

1. Open `Incident Analysis`
2. Select the ticket
3. Review trend and correlation evidence
4. Use `Forecasting` to test what happens next

### Scenario 3: False-positive storm

Use this when:

- many alerts are noisy
- you need to filter signal from noise
- you want to keep the operator workload small

Suggested prompt:

- Which ticket should I investigate first?

Suggested path:

1. Open `Advisory`
2. Simulate the scenario
3. Pick the top-ranked action
4. Validate before approval

### Scenario 4: Correlated incident cluster

Use this when:

- several services fail together
- you suspect a dependency problem
- the blast radius is growing

Suggested prompt:

- Which node is most likely the root cause?

Suggested path:

1. Open `Analysis Builder`
2. Inspect the topology graph
3. Run a scenario
4. Review root-cause and fusion action results

## 9. How The Data Flows

Most values on the pages come from one of these places:

- incident list and detail API
- observability and analytics API
- report preview API
- event stream API
- simulation and action APIs

This is why some pages feel like live data and others feel like a guided scenario:

- live observability = backend data
- recommended actions = backend report preview
- scenario cards = manual examples you choose

## 10. Useful URLs

- `http://localhost:5173/#/incident-analysis`
- `http://localhost:5173/#/stability`
- `http://localhost:5173/#/action-center`
- `http://localhost:5173/#/advisory`
- `http://localhost:5173/#/analysis-builder`
- `http://localhost:5173/#/events`
- `http://localhost:5173/#/audit-replay`

## 11. Troubleshooting

### I see “No incident data available”

That means the incident API returned no rows. Check the backend and make sure incident data exists.

### I see a 404 for incidents

That usually means the frontend is not reaching the backend correctly. Make sure the backend is running and the frontend dev server is restarted.

### The ticket list is empty

Open the backend and confirm the incident table has data.

### I do not know what to click

Start here:

1. `Incident Analysis` for one ticket
2. `Advisory` for action guidance
3. `System Stability` for health and database-linked tickets
4. `Action Center` if you want to approve or reject an action

## 12. Quick Reference

- `Incident Analysis` = investigate a ticket
- `Incident Detail` = inspect the full record
- `Analysis Builder` = topology reasoning
- `Advisory` = recommend and simulate
- `Action Center` = act
- `System Stability` = health and related tickets
- `Events` = stream and lineage
- `Audit & Replay` = history and traceability
