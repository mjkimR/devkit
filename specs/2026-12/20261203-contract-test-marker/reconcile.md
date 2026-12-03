---
reconcile_id: REC-contract-test-marker
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
formal_docs:
  design: "none: the DESIGN documents cover only the delivery and distribution areas; none describes document lookup, test configuration or a pytest plugin, and the index file format is a capability interface (CAP-DOCS-contract-evidence 4.4)"
  domain: "none: the DOMAIN documents cover delivery and distribution; the contract marker adds no domain entity or lifecycle"
  operations: "none: no operations document routes pytest runs or document lookup; the five cover assignment attention, distribution sync, host hooks, MCP refusals and search routing, and CI workflow files are unchanged"
---

# Reconciliation: `SPEC-contract-test-marker`

## Contract comparison

The targets follow `PROP-contract-test-marker-target` and the diff `a3a372836..HEAD`.

- `CAP-DOCS-contract-evidence` (new, `target-docs.md` section 1): 3.1 rules Marker form, Plugin, Activation,
  Validation at collection, Canonical IDs and Opt-out match `adapters/pytest_plugin.py`,
  `features/evidence/services/marks.py` (`rule_arguments`) and `usecases/validate.py`; verified by
  `tests/integration/adapters/test_pytest_plugin.py` (every marker form, five malformed forms, three unresolved
  forms, Git tree without documents, `DEVKIT_ROOT_NESTED`, no project load without markers, opt-out) and the E2E
  xdist run. 3.2 Collected index, Index needs collect-only and Counted tests match `services/index.py`,
  `services/marks.py` (`counting`) and `pytest_configure`; verified by the index test and unit tests. 3.3 Evidence
  report, Plugin disabled, Collection unavailable, Selection and Missing evidence is data match
  `repositories/collection.py`, `usecases/collect.py`, `usecases/report.py` and `cli/commands.py`; verified by
  `tests/integration/features/evidence/test_report.py` and `tests/e2e/features/evidence/test_evidence.py`. 3.4
  Workspace configuration matches the ten pytest sections; verified by
  `tests/integration/package/test_pytest_configuration.py`. Section 4 lists the interface, output lines, JSON and
  index keys, exit and error codes; section 5 is the target's example.
- `CAP-DOCS-document-lookup`: Out-of-Scope names `devkit docs evidence` as owned by `CAP-DOCS-contract-evidence`
  (`target-docs.md` section 2); its own contracts are unchanged.
- `ARCH-05-2-components` (`target-docs.md` section 3): 1.1 names `adapters/pytest_plugin.py` beside `adapters/cli.py`;
  1.2 adds the external `pytest11` group registered by `devkit-docs`; the component table and diagram name the
  `evidence` feature.
- Glossary (`target-docs.md` section 5): new term Contract marker in section 2.

Support, not Living Spec targets: `.devkit/architecture.toml` (feature `evidence` with its two edges, no
`public_modules` change), `docs/development/reference/README.md` (the `devkit_docs` row adds the capability),
`packages/devkit-docs/README.md` (module map, plugin, opt-out) and `guides/INSTALL_GUIDE.md` (upgrade bullet with no
version reference), each named in the write scope.

## Not changed

- The release version: the minor bump is a release-time consequence (`ARCH-07-deployment` section 1).
- No existing test gains a `contract` marker (backfill proposals).

## Entrypoints

`devkit spec entrypoints derive` proposes no change: `CAP-DOCS-contract-evidence` already declares its doorways
(`adapters/pytest_plugin.py` and `features/evidence/`); `CAP-DOCS-document-lookup` was touched only for its scope
wording. The other candidates are configuration files, tests, READMEs and the guide, which are not doorways.

## Review fixes

`review-01` finding 2 reworded `CAP-DOCS-contract-evidence` 3.3 Selection to the implemented behavior (every
capability not historical or of a terminal status, whatever its namespace), as the spec assumption states. `reconcile-check-01` P3 findings: 3.3 Selection now states the case-insensitive
`--area` match, and 4.1 documents the header and `fix:` lines of the collection error text.

## Deferred work and source feedback

No source feedback is linked to this spec. The pre-existing tomlkit `_insert_after` failures in devkit-dist E2E
tests are already recorded as feedback by the Host and are unrelated to this change.
