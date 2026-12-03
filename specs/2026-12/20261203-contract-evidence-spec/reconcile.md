---
reconcile_id: REC-contract-evidence-spec
status: resolved
targets: []
formal_docs:
  design: "none: the diff adds contract markers to existing test modules only; no DESIGN document describes a test module or marker, and no source, CLI, format or code changes"
  domain: "none: no domain entity, lifecycle or term changes; the contract marker and rule IDs are owned by CAP-DOCS-contract-evidence, which this change uses unchanged"
  operations: "none: no operations document routes test runs or evidence reports, and no procedure, CI workflow or configuration changes"
---

# Reconciliation: `SPEC-contract-evidence-spec`

## Contract comparison

The diff `0073a5806..HEAD` adds `contract` marker decorators (and `import pytest` where a file lacked it) to 247 test
functions in `packages/devkit-spec/tests/`, `packages/devkit-adaptive/tests/` and four in-source rule test
directories of the spec bundle. No test body, assertion, fixture, source module, CLI or document changes.

- Capability rule status is not stored in `docs/`: `devkit docs evidence` computes it from the markers at collection
  (`CAP-DOCS-contract-evidence`). No capability text changes; the 162 primary rules keep their wording, and the rules
  left uncovered stay as written (reported unverified in the final change report).
- The marker form, collection-time validation and report behave as `CAP-DOCS-contract-evidence` states; every added
  rule ID resolved at collection (7670 tests collected, no error).
- `.devkit/installation.json` changed only as `devkit sync` output (receipt hashes of the edited in-source rule
  tests); it is not a Living Spec document.

## Not changed

- No use case, architecture document, glossary term or ADR: the change adds no behavior, component or decision.
- No new tests were written; rules without a verifying test remain uncovered, as the accepted scope requires.

## Entrypoints

`devkit spec entrypoints derive --spec specs/2026-12/20261203-contract-evidence-spec` proposes no candidate: the
boundaries are test directories and the reconcile has no targets.
