---
reconcile_id: REC-shared-test-clock
status: resolved
targets:
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
formal_docs:
  design: "none: FakeClock and Deadline own local arithmetic with no persisted format or cross-process protocol."
  domain: "none: The scope collector retains the same total, computation and per-source budget meanings."
  operations: "none: Git pipe timeouts, cleanup and the scope timeout reports keep the same action owners."
---

# Reconciliation for `SPEC-shared-test-clock`

`ARCH-05-2-components` section 1.3 identifies the development tool as the owner of
`devkit_dev.testing.FakeClock`. Its `root_modules` declaration matches `.devkit/architecture.toml`.
Only the development wheel contains the module. The core and spec wheels declare no dependency on it.
`ADR-shared-test-clock` records the decision promoted at handoff.

The CI/CD guide shows a per-test subclass and the two package-local commands.
Both consumer tests import the same helper from the workspace and run independently from each package.
The two targets contain no planned marker for this work. No capability, use case or screen changes.

| Responsibility | Source and verification |
| --- | --- |
| Design | `tools/devkit-dev/src/devkit_dev/testing.py` stores one reading per instance. The core deadline computes expiry from its protected reading method. Isolation, invalid input and exact cutoff tests cover the in-memory behavior. |
| Domain | `Collector` in `scope/services/collection.py` still allocates a finalization reserve. The integration test advances only the total and computation budgets, then observes zero comparisons and a positive reserve. |
| Operations | `scope/repositories/collection_git.py` still bounds Git reads with real source deadlines. Tests exercise both a slow process group and a descendant retaining output pipes. No recovery action or timeout code changes. |
