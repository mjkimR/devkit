---
id: FB-wave-reserved-registration-scope
title: Clarify where to declare a manual feature registration in a wave graph
scope: repo
kind: friction
category: docs-mismatch
target: spec-tasks and spec-delegate worker scope guidance
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-12
---

# [FB-wave-reserved-registration-scope] Clarify where to declare a manual feature registration in a wave graph

## 1. Friction

- **Context** A feature implementation had explicit authority to add an independent feature in
  `.devkit/architecture.toml`. The initial wave assigned the registration to the task defining its types.
- **Expectation** A task can name the exact source file for its feature declaration.
- **Actual** The graph refused the reserved path. The worker guidance discusses
  `.devkit/architecture.toml` alongside generated outputs even when a feature registration is manual.
- **Workaround** The orchestrator kept the approved edit outside the leaf scope and recorded it in
  the plan and wave handoff. The Host received the original literal scope for inspection.
- **Suggestion** Add a manual-registration example to the wave procedure. Distinguish a Host-authorized
  source edit from the tracked outputs of sync. This can avoid one rejected graph and a scope ambiguity
  without allowing delegated writes under `.devkit/`.

## Diagnostic Details

- **Reproduction** Add the explicit architecture file to a wave task and run
  `uv run devkit spec wave check --unit <unit>`.
- **Expected / Actual** The graph required an orchestrator assignment instead of the literal leaf boundary.
- **Versions** Development handoff at 6ee11c7.
- **Conditions** Codex emulated host with a two-wave graph and an authorized feature registration.
- **Workarounds Attempted** Removing the reserved path from leaf assignments made the graph valid.
- **Related Assets** `SPEC-dispatch-alpha`, spec-orchestrate wave procedure and spec-delegate worker scope checks.

## Evidence

```text
SPEC_WAVE_RESERVED_OUTPUT T-01 boundary '.devkit/architecture.toml' intersects reserved '.devkit'
FIX Remove the reserved output from the assignment and give its production to the orchestrator
WAVE_CHECK valid after moving the assignment
```

## Disposition

Resolved under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/`.
`spec-tasks/SKILL.md` and `spec-orchestrate/references/waves.md` put the authorized manual registration
in the plan and orchestrator handoff, outside leaf boundaries. `spec-delegate/references/worker.md`
checks the initial authority and actual edit separately from sync provenance before adding a path
to inspection.

`test_manual_registration_stays_with_the_orchestrator` failed before the guidance change and passed
after it. The sync receipt regression passed and the wave check for `SPEC-dispatch-alpha` returned
`valid`. Review confirmed that leaf permissions and the three sync checks are unchanged.
