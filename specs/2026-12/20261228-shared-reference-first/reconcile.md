---
reconcile_id: REC-shared-reference-first
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/direction/intents/delivery/adaptive-evidence.md
    resolution: modified
formal_docs:
  design: "none: The bundle uses the existing constitution and context directory without changing distribution or routing mechanisms."
  domain: "none: Experiment and test describe the purpose of an action in the guidance. No domain entity or stored representation changes."
  operations: "none: Existing sync deploys the context file. No command, configuration or recovery procedure changes."
---

# Reconciliation for `SPEC-shared-reference-first`

- AC-01 to AC-03. `CAP-HARN-agent-guidance#reference-first` covers the development constitution and
  `context/reference-first.md`. The installed bundle tests check that both approaches use the same
  decision rule, including the local exception and independent verification.
- AC-04. `CAP-DLV-adaptive-development#upstream-investigation` and
  `CAP-DLV-adaptive-development#trial-selection` point to that rule. The Adaptive skill and its
  evidence reference retain the triggers for revisiting a choice, comparing trials and stopping.
- The existing adaptive-evidence Intent now covers both modes. The parser example preserves a
  regression test even when the solution is known. No planned rule or user workflow changes.
