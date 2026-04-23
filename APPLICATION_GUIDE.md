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
