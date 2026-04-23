# UI Prescription

This frontend now uses a shared visual language intended to stay consistent across new screens and future redesigns.

## Visual Direction

- Light, editorial dashboard on a soft paper background
- White cards with subtle borders and restrained shadows
- Blue as the primary operational accent
- Red reserved for authoritative critical states
- Typography sized for quick scanning: section headers, labels, helper text, and large KPI values

## Project Vocabulary

Use content that matches the incident intelligence domain:

- Tickets and incidents
- Entropy and instability
- Propagation and dependency graphs
- Advisories and remediation actions
- Economics, ROI, and investment priority

## Shared Layout Rules

- Prefer the app shell, sidebar groups, and page headers instead of per-page ad hoc navigation
- Use shared card and panel components for most sections
- Use the control workspace frame for command, advisory, and action-oriented pages
- Keep timestamps, state labels, and decision summaries visible in the page chrome

## Shared Tokens

- Background: `#f5f7fb`
- Surface: `#ffffff`
- Border: `#d8e1ec`
- Primary: `#1d4ed8`
- Critical: `#b91c1c`

## Reuse Guidance

- Command Center should read like an operational cockpit
- Analysis Builder should read like a graph and scenario workbench
- Detail pages should read like evidence-first review panels
- Reporting pages should read like audit and governance surfaces
