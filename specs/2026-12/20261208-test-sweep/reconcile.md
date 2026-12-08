---
reconcile_id: REC-test-sweep
status: resolved
targets: []
formal_docs:
  design: "none: the diff changes test code, test support, pytest and pyright paths and one call-time default in scripts/releases/prepare.py; no DESIGN document describes a test module, test support or the release preparation script"
  domain: "none: no domain entity, lifecycle or glossary term is introduced, renamed or retired; the change touches tests and test support only"
  operations: "none: no operations document routes test runs or release preparation, and no command, CI workflow or procedure changes"
---

# Reconciliation: `SPEC-test-sweep`

## Living Spec Impact

No Living Spec document changes. The diff `144d24b6a..HEAD` changes test modules, test support packages
(`coresupport`, `distsupport`, `testsupport`, `docs_support`, `spec_support`), package root conftests, pytest
`pythonpath` and pyright `extraPaths` entries, the viewer frontend tests, rule test folders that ship in bundles,
the `devkit sync` receipt `.devkit/installation.json`, and one product line set: `scripts/releases/prepare.py`
resolves its default builder when called instead of at definition time, with unchanged behavior for every caller
(none passes a builder outside the tests).

- Capabilities and use cases: no command, output, advisory code, file format or rule text changes, so no capability
  rule or use case step changes. `devkit rules check` and `rules check --ci --base 144d24b6a` pass on the final tree.
- Contract evidence: moved and merged tests keep their `pytest.mark.contract` markers (review-01 compared the moved
  function bodies and decorators). The only marker that left the suite is
  `CAP-INT-mcp-services#explicit-source` on the deleted spec-package copy (F4b.14); the agt tests that own that
  contract still carry it, so the rule keeps its evidence.
- `CAP-DLV-adaptive-development`: decision 4 keeps one adaptive formal lifecycle parameter, so its adaptive-dev
  evidence runs the DESIGN role at the `docs` root; the DOMAIN and OPS roles and the namespace root keep their
  evidence through the shared `docs_support.formal_lifecycle` harness in the spec suite. The rules and their wording
  are unchanged (bounded statement in `plan.md` section 1).
- Architecture: the new helpers live in each package's `tests/support/` and the moved tests mirror their sources
  (`ARCH-05-2-components`); rule tests that ship to consumers keep a local `GIT_*` filter instead of importing
  repository test support. No architecture statement changes.
- Removed paths: `packages/devkit-spec/tests/integration/features/delivery/test_handoff_error_modes.py`,
  `.../delivery/test_session_units.py` and `.../proposals/test_binding_guidance.py`. No document links to them; their
  tests moved to the unit tier or were deleted by decision 3 (accounting in `materials/measurements.md`).

## Contract comparison

- AC-01: F6.1 patches the name the commands module looks up, F4a.1 asserts an incomplete pair with a second task,
  F7.1 asserts the target file and message; the wave 1 leaves ran each mutation (fails under mutation, passes on the
  product).
- AC-02: each listed finding asserts one exact outcome (review-01 contract lens); F1.3 times only the lock wait.
- AC-03: after the review-01 fixes (`a5afab898`, whose test tree is the final one), every touched timing and date
  target passed 20 of 20 runs: the isolated execution lifecycle file, the base-advance lock test, the integration
  pull-request and CLI files, the gate interrupted run, the workflow handoff ask flow, the three proposal handoff merge
  tests, the kind table file, the `spec_format` rule tests and the two viewer frontend files. No budget, timeout or
  retry was raised and the X6 guard is unchanged.
- AC-04: F1.1 memoizes only the root `Workspace`; templates are copied before any write; the wheel cache keys on
  content, mode bits and the build environment; one uncached rebuild-equality test remains; `prepare.py` resolves
  its builder at call time.
- AC-05: each shared helper has one definition; no test module imports another test module or uses `__wrapped__`;
  `isolated_git` and its session companion strip `GIT_*` and set `GIT_CEILING_DIRECTORIES`; `uv.lock` is unchanged.
- AC-06 and AC-07: collected IDs went from 8341 to 8324; every missing ID is a decided removal, merge, move or rename
  (`materials/measurements.md`).
- AC-08: every listed check exits 0 on the final tree; wall time 207.5 s before and 150.1 s after.

## Deferred work and source feedback

No deferred work. Observations recorded as feedback in this unit: `FB-wave-replay-traceback-on-corrupt-history`,
`FB-id-convention-duplicate-numeric-message` and `FB-isolated-cleanup-retry-load-flake`. The report-only findings
stay as the Non-Goals list them. No source feedback was carried from Planning.
