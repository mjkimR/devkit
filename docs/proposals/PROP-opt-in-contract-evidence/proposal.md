---
id: PROP-opt-in-contract-evidence
title: Make contract evidence opt-in and retire inline review rule markers
summary: "Replace computed rule status tokens with honest link-presence tokens, make the devkit-contract pytest plugin non-blocking by default, retire inline review rule markers and mandatory coverage audits, and fix drift-reconciliation guidance."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
boundaries:
  owns:
    - docs/capabilities/
    - docs/decisions/2026-12/
    - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-docs/tests/
    - packages/devkit-dist/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/tests/
    - packages/devkit-catalog/src/devkit_catalog/maintenance/
    - packages/devkit-catalog/tests/
    - pyproject.toml
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-opt-in-contract-evidence] Make contract evidence opt-in and retire inline review rule markers

## 1. Background & Hypothesis

Empirical inspection of the repository after `MS-capability-contract-status` shows heavy annotation and enforcement
overhead for 100% rule-level contract traceability:

- 62 active capabilities hold 730 rules (`implemented: 593` comprising 562 pytest rules and 31 viewer-only rules,
  `review: 137`, `unverified: 0`, `planned: 0`, `partial: 0`), requiring ~1,100+ annotations across the repository:
  966 `@pytest.mark.contract` decorators (2,041 links), 32 dual-maintained Vitest tags, and 137 `[review]` markers.
- `pytest --collect-only` reporting `implemented` overstates semantic verification because test collection proves link
  existence, not test execution or behavioral proof.
- The always-on `devkit-contract` `pytest11` plugin can block external consumers and `build-verify` at test collection,
  while `spec-review` marker-assertion audits and `reconcile-reviewer` P2 checks enforce 100% rule coverage even for
  rules where traceability adds friction rather than value.
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`) contains a coverage-gap contradiction with current review/evidence expectations.

**Hypothesis**: Replacing `implemented`/`unverified` with honest link-presence status tokens, making `devkit-contract`
opt-in or warning-only by default, retiring `[review]` inline markers and mandatory coverage audits, and repositioning
`@pytest.mark.contract` as opt-in high-value invariant links will sharply reduce annotation and review friction while
preserving `<CAP ID>#<slug>` rule addressing and on-demand CLI inspection.

## 2. Technical Spike Questions

- **Q1 (Link-presence status tokens)**: Which honest link-presence tokens should replace `implemented` and `unverified`
  in `CAP-DOCS-contract-evidence` (`linked` / `unlinked` vs `covered` / `uncovered`), and what exact ADR revisions are
  needed for `ADR-collected-rule-evidence` and `ADR-computed-rule-status`?
- **Q2 (`devkit-contract` pytest11 plugin default)**: Should the `devkit-contract` `pytest11` plugin become opt-in
  (`-p devkit-contract` / explicit CLI invocation) or warning-only by default so external consumers and `build-verify`
  are not blocked at test collection (revising `ADR-contract-marker-plugin`)?
- **Q3 (Review role & drift-reconciliation contract)**: What exact rule-marker validation stays in `spec-review`,
  `reconcile-reviewer` (`CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`), and `drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`) once mandatory rule-coverage / marker-assertion audits and `[review]` markers retire?

## 3. Proposed Design & Impact

- **Honest link-presence tokens**: Replace `implemented`/`unverified` tokens in `CAP-DOCS-contract-evidence` and
  `packages/devkit-docs/src/devkit_docs/features/evidence/` with link-presence tokens (`linked`/`unlinked` or
  `covered`/`uncovered`), summarizing active (`linked`/`unlinked`), `partial`, and `planned` counts per area in
  `devkit docs evidence` and superseding/revising `ADR-collected-rule-evidence` and `ADR-computed-rule-status`.
- **Non-blocking default pytest plugin**: Change `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py` and
  entry-point/config wiring (`packages/devkit-docs/pyproject.toml`, `packages/devkit-dist/pyproject.toml`,
  `pyproject.toml`) so `devkit-contract` is opt-in or warning-only by default, revising `ADR-contract-marker-plugin`
  while keeping explicit validation available.
- **Retire `[review]` inline rule markers**: Remove `[review]` parsing, status handling, `RULE_REVIEW_TESTED`, and
  `--status review` from `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`, `features/documents/`,
  `features/evidence/`, and `docs` bundle guidance (superseding `ADR-review-rule-status` and amending
  `ADR-rule-markers`). Strip the 137 `[review]` annotations across `docs/capabilities/`.
- **Opt-in invariant links & review simplification**: Reposition `@pytest.mark.contract` as opt-in invariant links in
  `docs` and `spec` bundle guidance; drop mandatory rule-coverage and marker-assertion audits from `spec-review` and
  `reconcile-reviewer` (`CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`,
  `packages/devkit-spec/src/devkit_spec/bundles/spec/`).
- **Drift-reconciliation fix**: Fix the coverage-gap contradiction in
  `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`).

### Non-Goals

- **Scope Excluded**: Removing `<CAP ID>#<slug>` rule IDs (`RULE-capability-rule-ids`), `RULE-document-reference`, or
  executing test suites during `devkit docs evidence` collection.
- **Scope Excluded**: External evidence source scope routing or Vitest tag CI (`PROP-external-evidence-source-scoping`),
  or decoupling `[planned]` markers from `PROP`/`SPEC` work IDs (`PROP-decouple-planned-rule-markers`); bare `[planned]`
  and `[partial]` remain as inline progress indicators.
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr opt-in-contract-evidence "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept opt-in-contract-evidence --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with `devkit spec proposal handoff opt-in-contract-evidence`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-opt-in-contract-evidence --discard` deletes the Planning branch unmerged.
