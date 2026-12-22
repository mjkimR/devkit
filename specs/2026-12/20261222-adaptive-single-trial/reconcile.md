---
reconcile_id: REC-adaptive-single-trial
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-adaptive-single-trial.md
    resolution: modified
formal_docs:
  domain: "none: The Host and reviewer keep their existing roles and task identities."
  design: "none: Pending trial provenance uses existing checkpoint prose without any new schema or protocol."
  operations: "none: The comparison uses existing checks and recovery procedures without any new operator step."
---

# Reconciliation for `SPEC-adaptive-single-trial`

- `CAP-DLV-adaptive-development` assigns a single comparison to the Host and preserves independent
  reproduction for competing trials, including a sole survivor. The same rule applies during convergence.
- `UC-advance-an-idea` shows the single change and surviving competitor in E7 and PE6.
- `ADR-adaptive-single-trial` records the tradeoff and the need to carry a pending choice across checkpoints.
  The existing adaptive skill references cover both paths. The combined batch still requires independent
  review. No planned rules or deferred work remain in scope.
