---
reconcile_id: REC-frontend-contract-evidence
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/development/reference/viewer.md
    resolution: modified
formal_docs:
  design: "none: devkit docs refs CAP-DOCS-contract-evidence --direction in lists no DESIGN document; the evidence feature's mechanism is stated in its capability and source, and the viewer writer is a frontend script with no design document"
  domain: "none: no DOMAIN document names contract evidence, rule status or evidence sources; no entity or lifecycle state is added"
  operations: "none: no OPS document routes evidence collection; the one operations-facing fact (Node and the viewer frontend dependencies are needed for evidence in this repository) is the source's setup hint, the worktree setup and CAP-VIEW-repository-viewer section 6.1"
---

# Reconciliation: `SPEC-frontend-contract-evidence`

## Contract comparison

The targets follow `PROP-frontend-contract-evidence-target` and the diff `1a052c6c5..HEAD`; the decisions are
`ADR-external-evidence-sources`, `ADR-evidence-source-failure` and `ADR-vitest-rule-tags`.

- `CAP-DOCS-contract-evidence`: the planned rules are delivered. 3.3 rule 8 replaced **Evidence report**: the old rule
  is deleted and the replacement takes its name and position (`#evidence-report`); 3.5 rule 9 replaced **Lookup
  without collection** the same way (`#lookup-without-collection`, now naming `EVIDENCE_SOURCE_FAILED`). 3.7 rules
  1-6 lose their markers. Summary, section 1, In-Scope and Out-of-Scope name evidence sources and the indexes of one
  collection; 3.5 rule 6 adds `source` and the order of 3.7 rule 6. Sections 4.3 and 4.4 append `source=<name>`;
  4.5 adds `"source"` to both JSON `tests` items, the index-format sentence for sources and this repository's
  `[[tool.docs.evidence.sources]]` example; 4.6 names the degraded lookup after `EVIDENCE_SOURCE_FAILED`; 4.7 adds
  `EVIDENCE_SOURCE_FAILED` and the `DOCS_CONFIG_INVALID` row for a malformed entry and extends
  `RULE_EVIDENCE_UNCOLLECTED`; section 5 shows the `source=pytest` lines and one source test. Implementation:
  `features/evidence/services/sources.py`, `repositories/sources.py`, `usecases/collect.py`, `models/errors.py`.
- `CAP-DOCS-namespaces` section 3.1 items 1 and 7 (unnamed items): `[tool.docs]` keys `namespaces` and `evidence`,
  shape-only checking of `evidence` by every reader; 4.5 names the evidence example of the config template
  (`features/documents/repositories/config.py`).
- `CAP-VIEW-repository-viewer`: 6.1 rules 1-4 lose their markers; the section 6 introduction and the 6.1 paragraph
  name the suite as an evidence source and the Node precondition. The `Check:` sentences of all 28 rules of
  sections 4.4 and 4.5 named only frontend test files, each of which now carries the rule's tag, so they are removed
  and `devkit docs show` is the one source of a rule's tests (target blueprint). Implementation:
  `frontend/contract-index.ts`, `frontend/src/evidence/contractIndex.ts`, `frontend/vite.config.ts`,
  `scripts/viewer.sh`.
- `ARCH-05-2-components`: the `devkit_docs.features.evidence` row names evidence sources. No feature edge changed.
- `docs/development/reference/viewer.md` (scope extension of Task 2.1): `just viewer contract-index` and the
  worktree setup that installs the frontend dependencies.

Non-Living-Spec documents changed in step: `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`, the bundle
texts `reconcile-reviewer.md` and `spec-sync/SKILL.md` (projected by `devkit sync`).

## Rule evidence

`uv run devkit docs evidence CAP-DOCS-contract-evidence CAP-VIEW-repository-viewer --uncovered --limit 0` lists no
rule. Every delivered rule has a counted test: 3.7 rules by
`packages/devkit-docs/tests/integration/features/evidence/test_sources.py`, the unit merge test and the e2e source
test; 6.1 rules by the tagged `frontend/src/evidence/*.test.ts` tests.

Outcome against the baseline named in `spec.md` (the head with the source undeclared):
`CAP-VIEW-repository-viewer` went from `implemented=1 unverified=27 planned=4` to `implemented=32 unverified=0
planned=0`.

## Notes

- Development used the Node API fallback of `ADR-vitest-rule-tags` decision 5: `vitest list` calls no reporter hook,
  so the writer reads Vitest's collected tree from `createVitest(...).collect(..., { staticParse: false })`. Focus is
  read from the file task's `containsOnly`, which the public type does not declare;
  `frontend/src/evidence/contractIndexWriter.test.ts` runs the real writer on `it.only` and `describe.only`, so a
  Vitest change that drops it fails the suite.
- `ADR-evidence-source-failure` decision 4 still names the planned rule "Lookup without a source"; the delivered rule
  carries the name **Lookup without collection** as the target blueprint directs. Decisions are outside this unit's
  write scope; the arrow describes the same rule.
- Rule clauses no tagged test asserts, found while tagging (the rule still has tests for its central obligation):
  `#image-bounds` the 32-image and 16 MiB article budget, `#surfaces` the placement below the header,
  `#delivered-layout` the canonical bundle ID label, `#search` the namespace-plus-global scoping.

## Deferred work and source feedback

None. The unit carries no source feedback IDs.
