---
reconcile_id: REC-docs-list-area-notice
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes devkit docs list or its area filter; the change adds one advisory to an existing command and no mechanism"
  domain: "none: no DOMAIN document covers document lookup; the change introduces no domain concept"
  operations: "none: no operations document routes devkit docs list; the command persists nothing and adds no operational route"
---

# Reconciliation: `SPEC-docs-list-area-notice`

## Contract comparison

The target follows the diff `9e55b6da1..HEAD`.

- `CAP-DOCS-document-lookup` section 3.4 rule 5 Area without a match matches
  `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py` (`_area_notices`, applied to the
  documents every other filter keeps, historical included) and `packages/devkit-docs/src/devkit_docs/base/errors.py`
  (`ListAreaNoMatchNotice`, level `NOTICE`). Section 3.1 rule 2 names the notice beside `DOCS_LIST_STATUS_UNKNOWN`,
  section 3.4 rule 2 points the `--area` filter to rule 5, and section 4.5 adds the `DOCS_LIST_AREA_NO_MATCH` row.
  Section 4.4 already states that notices always exit `0`, as `ARCH-08-1-agent-output` section 6 holds. The
  substring match of `--area` is unchanged.
- Verified by `packages/devkit-docs/tests/integration/features/documents/test_cli_documents.py`: five tests marked
  `contract("CAP-DOCS-document-lookup#area-without-a-match")` cover AC-01 to AC-05, and one more covers the
  historical-only match (Non-Goal 3). `devkit docs evidence CAP-DOCS-document-lookup#area-without-a-match` reports
  the rule `implemented` with no uncovered rule.
- The CLI adapter `cli/commands.py` already prints and serializes `ListResult.notices`; its text and JSON formats are
  unchanged, so sections 4.2 and 4.3 need no edit.
- The evidence feature's `_area_notices` helper is not shared: `evidence` depends on `documents` in
  `.devkit/architecture.toml`, so reusing it from `documents` would need a new, cyclic feature edge. `browse.py` holds
  a small list-specific helper instead.

## Consistency with other consumers

- `devkit docs evidence --area` (`CAP-DOCS-contract-evidence`) keeps its own `EVIDENCE_AREA_NO_MATCH` notice; the two
  notices now give `list` and `evidence` the same behavior for an unmatched area, with the same substring match.
- `devkit docs search`, `resolve`, `refs` and `supersession` take no `--area`; they are unaffected.
- No use case, architecture document or glossary term changes: the notice code is owned by the capability's error
  code table.

## Entrypoints

`CAP-DOCS-document-lookup` lists `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py`, the
command doorway, which this change leaves unchanged; `browse.py` and `errors.py` are internal to that doorway, so no
entrypoint changes.

## Source feedback

- `FB-docs-list-area-no-match-silent`: addressed in full by its suggestion (a `NOTICE` naming the existing areas in
  its fix, the match unchanged) and verified by the contract tests above. The code is `DOCS_LIST_AREA_NO_MATCH`,
  mirroring `EVIDENCE_AREA_NO_MATCH`, rather than the example `DOCS_LIST_AREA_UNKNOWN` the feedback named. The
  feedback file lives in another spec bundle, outside this worker's write boundary, so the Host records its
  `resolved` disposition naming `SPEC-docs-list-area-notice`.
