---
reconcile_id: REC-evidence-area-notice
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes devkit docs evidence or its area filter; the change adds one advisory to an existing command and no mechanism"
  domain: "none: no DOMAIN document covers documents or evidence; the change introduces no domain concept"
  operations: "none: no operations document routes devkit docs evidence; the command persists nothing and adds no operational route"
---

# Reconciliation: `SPEC-evidence-area-notice`

## Contract comparison

The target follows the diff `f048e2e9b..HEAD`.

- `CAP-DOCS-contract-evidence` section 3.3 rule 7 Area without a match matches
  `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/report.py` (`_area_notices`, applied to the
  selection before the area filter) and `models/errors.py` (`EvidenceAreaNoMatchNotice`, level `NOTICE`). Section 4.6
  states that the notice never changes the exit, as `ARCH-08-1-agent-output` section 6 holds for every notice; section
  4.7 adds the `EVIDENCE_AREA_NO_MATCH` row. Rule 4 (Selection) keeps its substring match unchanged.
- Verified by `packages/devkit-docs/tests/integration/features/evidence/test_report.py`: four tests marked
  `contract("CAP-DOCS-contract-evidence#area-without-a-match")` cover AC-01 to AC-04, and the existing selection tests
  still pass. `devkit docs evidence CAP-DOCS-contract-evidence --uncovered` does not list the new rule.
- The CLI adapter `cli/commands.py` already prints and serializes `report.notices`; its text and JSON formats are
  unchanged, so sections 4.3 and 4.5 need no edit.

## Consistency with other consumers

- `devkit docs show` takes no `--area`; its lookup and output are unchanged.
- `devkit docs list --area` (`CAP-DOCS-document-lookup`) uses the same case-insensitive substring match, which this
  change keeps; a list notice is a spec Non-Goal, so that capability is unaffected.
- No use case, architecture document or glossary term changes: the notice code is owned by the capability's error
  code table.

## Entrypoints

`CAP-DOCS-contract-evidence` already lists `packages/devkit-docs/src/devkit_docs/features/evidence/`, which holds
every changed source file; no entrypoint changes.

## Source feedback

- `FB-evidence-area-filter-no-match-silent`: addressed in full by its first suggestion and verified by the four
  contract tests above. The feedback file lives in another spec bundle, outside this worker's write boundary, so the
  Host records its `resolved` disposition naming `SPEC-evidence-area-notice`. Its alternative suggestion (capability ID
  prefix matching) was rejected by the user and is not deferred work.
