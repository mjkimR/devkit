---
reconcile_id: REC-code-sweep-coverage-protocol
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
  - file: docs/decisions/2026-12/20261212-code-sweep-coverage.md
    resolution: modified
formal_docs:
  design: "none: Only the main agent reads its same-run notes. No persistent or shared format was added."
  domain: "none: The report's existing finding identity and three decision outcomes remain local to one sweep."
  operations: "none: The main agent reports missing checks, private note residue and stale evidence in the same report."
---

# Coverage reconciliation for `SPEC-code-sweep-coverage-protocol`

`PROP-code-sweep-coverage-protocol-target` maps to three updated rules with retained names and five new
rules in `CAP-DLV-maintenance-sweep`. The eight traces in `ADR-code-sweep-coverage` now cite delivered
rule IDs. Existing `ADR-maintenance-sweep` references still resolve. No planned markers were delivered
or left in the targets. No deferred work or source feedback remains.

- Design. The essential code-sweep router keeps invocation, ordered decisions and exit.
  `references/run-protocol.md` owns scratch, discovery, batch returns and comparison. Its heading
  derivation consumes the existing eight checklists without a second index. The walkthrough and
  `test_code_sweep.py` cover the split, private directory and inline fallback.
- Domain. `CAP-DLV-maintenance-sweep` owns the report fields. Coverage, dropped and P3 counts are
  independent of outcomes. `UC-run-a-maintenance-sweep` steps 2–5 and scenarios 5–10 exercise
  cross-batch evidence, incomplete work, empty runs and freshness. The CLI output row remains intact.
- Operations. Protocol steps 5–6 distinguish the presentation evidence from intake state. Cases 6–7
  in `PLAN-code-sweep-coverage-protocol` separate a stale claim from an unexpected checkout change.
  Failure handling stays in the skill. No service, recovery owner or architecture boundary changed.

Entrypoint derivation offered the skill directory and the integration test for the capability and use case.
The existing capability entry through `SKILL.md` remains the doorway. The use case cites that capability.
Neither a directory nor a test is a narrower reading start.
