---
id: ADR-maintenance-sweep
title: Consolidate maintenance playbooks into one checklist sweep
summary: "For periodic maintenance passes, we replace the five maintenance playbooks with one checklist-driven sweep that routes agreed findings through the repository's development workflow and drop the weekly report, to cut repeated procedure, accepting removed presets and playbook IDs."
proposal: SPEC-maintenance-sweep
supersedes: [ADR-review-refactor-application, ADR-performance-pass, ADR-mcp-runtime-and-shared-artifacts, ADR-remove-overall-refactor]
status: accepted
created_at: 2026-12-10
---

# [ADR-maintenance-sweep] Consolidate maintenance playbooks into one checklist sweep

Superseded in part by `ADR-essential-delegation-package`: the clauses that the `maintenance` bundle ships one `sweep` playbook and
that a confirmed `spec` intake offer loads it; the sweep becomes the user-invoked `code-sweep` skill of
`essential:skills`, the `maintenance` bundle and the `maintenance/sweep` playbook ID are removed, and its checklist,
verified-finding, priority and decision-round clauses remain. Its routing clause is replaced: the skill carries only
its checklists and exit conditions, applies nothing and prescribes no application procedure, neither direct
application nor routing through a development workflow; the caller decides how agreed findings are applied.

## 1. Context & Problem Statement

The `maintenance` bundle shipped five playbooks, about 70 KB: `drift-reconciliation`, `weekly-report`,
`review-refactor`, `performance-pass` and `test-management`. Much of the text restated procedure the repository's
development workflow owns (branching, subagent edits, commits, review, work-item reports, integration), and
`performance-pass` read `review-refactor`'s application sections by heading, so a heading rename broke it. Each
playbook repeated the invocation gate, the unattended stop and the decision-round table. An agent loaded kilobytes of
procedure before the first judgment criterion, and every shared change had to be made five times.

## 2. Decision Drivers

- Judgment criteria an agent cannot derive, loaded only for the selected area.
- One owner for application procedure: the repository's development workflow.
- Shared parts stated once, with no cross-playbook heading coupling.
- Usable in repositories without the docs or spec bundles.

## 3. Considered Options

- **Keep five playbooks**: no change, but the repeated procedure and the heading coupling remain.
- **Trim each playbook in place**: smaller files, but five gates, five decision rounds and the coupling remain.
- **One checklist sweep** (selected): one router with four checklists; removes playbook IDs and presets consumers may
  have selected.

## 4. Decision Outcome

We decided to replace the five playbooks with one `sweep` playbook, because a router with per-area checklists keeps
the judgment criteria while the repository's workflow owns application.

- The `maintenance` bundle ships one playbook, `sweep`, with only the implicit `all` preset; `weekly-report`,
  `drift-reconciliation`, `review-refactor`, `performance-pass`, `test-management` and the presets `upkeep`,
  `reporting`, `refactoring`, `performance` and `testing` are removed with no alias.
  → `CAP-DLV-maintenance-sweep#one-sweep-playbook` (MUST)
- The entry gate, unattended stop and decision round are stated once in the router.
  → `CAP-DLV-maintenance-sweep#entry` (MUST), `CAP-DLV-maintenance-sweep#one-decision-round` (MUST)
- Agreed findings are applied through the repository's normal development workflow; the playbook holds no
  branching, editing, review or integration procedure.
  → `CAP-DLV-maintenance-sweep#route-through-the-development-workflow` (MUST)
- Measurement protocol, behavior-preservation evidence and test assessment criteria stay as checklist items.
  → `CAP-DLV-maintenance-sweep#area-checklists` (MUST), `CAP-DLV-maintenance-sweep#native-test-checks` (MUST)
- Docs drift checks that need `devkit docs` apply only where the docs or spec bundles are installed.
  → `CAP-DLV-maintenance-sweep#docs-drift-without-spec` (MUST)
- Weekly reporting and its publication are dropped with no replacement.

Supersedes in part `ADR-review-refactor-application`: all of its remaining decisions, namely the surface batches,
reachability evidence, layered placement, contract removals as own work items and its review, report and integration
approval clauses; the sweep's refactor checklist keeps the review criteria and the workflow owns application.

Supersedes in part `ADR-performance-pass`: all of its decisions, namely the separate playbook, classification by
observable behavior, unprofiled interleaved measurement and reuse of review-refactor application; the sweep's
performance checklist keeps the classification and measurement protocol.

Supersedes in part `ADR-remove-overall-refactor`: the `review-refactor` route and application clauses, the `performance-pass` work item clause and the `review-refactor` Confirmation item; agreed sweep findings go through the repository's development workflow.

Supersedes in part `ADR-mcp-runtime-and-shared-artifacts`: the weekly report clauses and their consequences; devkit ships no weekly report playbook. The Host approval clause remains in force.

## 5. Consequences

- **Positive**: one playbook of about 25 KB instead of 70 KB; shared parts and application have one owner; the
  checklists work without the spec bundle.
- **Negative / Risks**: a project selecting a removed preset gets `SELECTION_INVALID` naming `all`; a reference to a
  removed playbook ID no longer resolves; weekly reports are no longer supported.
- **Follow-ups**: none.

## 6. Confirmation

- `packages/devkit-catalog/tests/integration/bundles/test_bundles.py` and
  `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`.
- The restating IDs of Decision Outcome, checked by `devkit rules check`.
