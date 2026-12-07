---
id: PROP-opt-in-contract-evidence
title: Make contract evidence opt-in and retire inline review rule markers
summary: "Replace computed rule status tokens with linked/unlinked link-presence tokens, keep devkit-contract autoloaded while non-blocking by default, retire inline review rule markers and mandatory coverage audits, and fix drift-reconciliation guidance."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
boundaries:
  owns:
    - docs/architecture/ARCH-05-2-components.md
    - docs/capabilities/
    - docs/decisions/
    - docs/steering/glossary.md
    - guides/INSTALL_GUIDE.md
    - packages/devkit-docs/README.md
    - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-docs/tests/
    - packages/devkit-dist/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/base/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/src/devkit_spec/features/governance/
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

**Hypothesis**: Replacing `implemented`/`unverified` with `linked`/`unlinked` link-presence status tokens (avoiding
collision with the orthogonal `covered`/`uncovered` raw test-count fields on `devkit docs evidence`), keeping
`devkit-contract` autoloaded for `@pytest.mark.contract` registration while making validation non-blocking by default,
retiring `[review]` inline markers and mandatory coverage audits, and repositioning `@pytest.mark.contract` as opt-in
high-value invariant links will sharply reduce annotation and review friction while preserving `<CAP ID>#<slug>` rule
addressing and on-demand CLI inspection.

## 2. Technical Spike Questions

- **Q1 (Link-presence status tokens & exact migration)**: Settle `linked`/`unlinked` as the link-presence status tokens
  replacing `implemented`/`unverified` in `CAP-DOCS-contract-evidence` (since `covered`/`uncovered` already exist as
  orthogonal raw test-count fields on `devkit docs evidence` in `CAP-DOCS-contract-evidence` and
  `ADR-computed-rule-status` clause 4). What exact CLI/JSON/filter migration (`--status linked` / `--status unlinked`,
  JSON schema fields) and ADR updates (`ADR-collected-rule-evidence`, `ADR-computed-rule-status`, `ADR-rule-show`
  clause 2, and `ADR-capability-rule-ids` clause 8) are required?
- **Q2 (`devkit-contract` pytest11 plugin default)**: How should `[project.entry-points.pytest11]` stay autoloaded so
  `@pytest.mark.contract` remains registered across all workspace packages under `--strict-markers` and `devkit rules test`
  without editing unowned package `pyproject.toml` files, while making validation non-blocking (no-op or warning-only)
  by default unless explicitly requested (revising `ADR-contract-marker-plugin`, `ARCH-05-2-components`,
  `packages/devkit-docs/README.md`, and `guides/INSTALL_GUIDE.md`)?
- **Q3 (Review role & drift-reconciliation contract)**: What exact rule-marker validation stays in `spec-review`,
  `reconcile-reviewer` (`CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`), and `drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`) once mandatory rule-coverage / marker-assertion audits and `[review]` markers retire?

## 3. Proposed Design & Impact

- **Honest link-presence tokens (`linked`/`unlinked`)**: Replace `implemented`/`unverified` status tokens in
  `CAP-DOCS-contract-evidence` and `packages/devkit-docs/src/devkit_docs/features/evidence/` with `linked`/`unlinked`
  (preserving orthogonal `covered`/`uncovered` raw test-count fields), migrate CLI `--status` filters and JSON output,
  summarize active (`linked`/`unlinked`), `partial`, and `planned` counts per area in `devkit docs evidence`, and
  update/supersede `ADR-collected-rule-evidence`, `ADR-computed-rule-status`, `ADR-rule-show` (clause 2), and
  `ADR-capability-rule-ids` (clause 8).
- **Non-blocking autoloaded pytest plugin**: Keep `[project.entry-points.pytest11]` autoloaded in
  `packages/devkit-docs/pyproject.toml` so `@pytest.mark.contract` stays registered across all workspace packages under
  `--strict-markers` and `devkit rules test` without touching unowned package `pyproject.toml` files, while changing
  `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py` and config wiring (`packages/devkit-dist/pyproject.toml`,
  `pyproject.toml`) so validation is non-blocking (no-op or warning-only) by default unless explicitly requested; update
  `ADR-contract-marker-plugin`, `ARCH-05-2-components`, `packages/devkit-docs/README.md`, and `guides/INSTALL_GUIDE.md`.
- **Retire `[review]` inline rule markers in lockstep**: Remove `[review]` parsing, status handling, `RULE_REVIEW_TESTED`,
  and `--status review` from `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`, `features/documents/`,
  `features/evidence/`, and `docs` bundle guidance, alongside lockstep removal of `REVIEW` and `ReviewMalformedNotice`
  (`SPEC_REVIEW_MALFORMED`) from `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`,
  `packages/devkit-spec/src/devkit_spec/base/errors.py`, and `CAP-GOV-spec-rules.md` (superseding
  `ADR-review-rule-status` and amending `ADR-rule-markers`). Strip the 137 `[review]` annotations across
  `docs/capabilities/`, and update **Contract marker** and **Rule status** in `docs/steering/glossary.md` in Wave 1.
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
