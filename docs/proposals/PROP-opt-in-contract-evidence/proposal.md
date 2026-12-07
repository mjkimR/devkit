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
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-opt-in-contract-evidence] Make contract evidence opt-in and retire inline review rule markers

## 1. Background & Hypothesis

Inspection of the repository at the Planning head (`materials/options.md`) shows heavy annotation and enforcement
overhead for rule-level contract traceability:

- 62 active capabilities in 18 areas hold 730 rules: `implemented: 593` (561 with pytest tests only, 31 with viewer
  Vitest tests only, 1 with both), `review: 137`, `unverified: 0`, `planned: 0`, `partial: 0`. The repository carries
  958 `@pytest.mark.contract` decorators, 2,201 test links across both evidence sources and 137 `[review]` markers.
- `pytest --collect-only` reporting `implemented` overstates semantic verification: collection proves that a counted
  test names a rule, not that it ran or verifies the rule.
- The always-on `devkit-contract` `pytest11` plugin fails collection of any module with an invalid or unresolved
  marker, so a rule rename stops unrelated runs (consumer suites, `build-verify` worktrees), and `devkit docs evidence`
  fails entirely with `EVIDENCE_COLLECTION_FAILED` on one stale marker (`envelopes/scout-01.yaml`).
- `spec-sync` must add a test, a `[review]` marker or a written reason for each delivered rule, `reconcile-reviewer`
  reports a missing one as P2, and `spec-review` audits each added marker's assertions, even where traceability adds
  friction rather than value.
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`) records every rule without a collected test, `[planned]` rules included, as a
  coverage gap, while the delivery roles treat the same rule as a required action.

**Hypothesis**: Replacing `implemented`/`unverified` with `linked`/`unlinked` link-presence status tokens (avoiding
collision with the orthogonal `covered`/`uncovered` raw test-count fields), keeping `devkit-contract` autoloaded for
`@pytest.mark.contract` registration while turning validation into warnings unless strict validation is requested,
retiring `[review]` markers and mandatory coverage audits, and repositioning `@pytest.mark.contract` as an opt-in link
for high-value invariants will sharply reduce annotation and review friction while preserving `<CAP ID>#<slug>` rule
addressing and on-demand CLI inspection.

## 2. Technical Spike Questions

- **Q1 (Link-presence status tokens & exact migration)** — settled (`PADR-opt-in-contract-links`): statuses
  `planned`, `partial`, `linked`, `unlinked` in that order; summary and JSON `statuses` carry those four keys;
  `--status` accepts the four, and `implemented`, `unverified` and `review` become `ARGUMENT_INVALID` whose `[FIX]`
  names the replacement or the retirement; `devkit docs evidence` adds per-area counts. ADRs: supersedes
  `ADR-review-rule-status` entirely and `ADR-computed-rule-status` (clauses 1 and 4) and `ADR-rule-show` (clause 2) in
  part; `ADR-capability-rule-ids` clause 8 is superseded in part by `PADR-warning-contract-validation` (the stale-marker
  sentence), not by the token change.
- **Q2 (`devkit-contract` pytest11 plugin default)** — settled (`PADR-warning-contract-validation`; the user chose
  no strict opt-in for this repository): the entry point and the marker registration stay;
  an invalid or unresolved argument is a pytest warning and its link is dropped; `--contract-strict` or the ini option
  `contract_strict` restores the collection error; the index lists invalid arguments and `devkit docs evidence`
  reports each as `EVIDENCE_MARKER_INVALID` without failing. No `pyproject.toml` or CI workflow changes.
- **Q3 (Review role & drift-reconciliation contract)** — settled (`PADR-opt-in-contract-links` clause 6): no rule-marker
  or coverage validation stays in `spec-sync`, `reconcile-reviewer` or `spec-review`; a marker the diff adds is
  reviewed as any other test change; `drift-reconciliation` reads a rule without a counted test as neither a mismatch
  nor a coverage gap and uses collected tests as supporting evidence only.

## 3. Proposed Design & Impact

The planned rules are in `CAP-DOCS-contract-evidence`; every removal and non-rule change is in `target-docs.md`.

- **Link-presence status (`linked`/`unlinked`)**: `CAP-DOCS-contract-evidence` rules **Link-presence status** and
  **Status selection by link** replace **Computed status** and **Status selection**; **Area summary** adds one
  `[EVIDENCE_AREA: <area> rules= linked= unlinked= planned= partial=]` line per area of the selection before
  `[EVIDENCE_SUMMARY: ...]` and `summary.areas` in JSON. `covered`/`uncovered` keep their meaning. Source:
  `packages/devkit-docs/src/devkit_docs/features/evidence/`.
- **Warning validation in the autoloaded plugin**: rules **Validation with warnings** (replacing **Validation at
  collection**, keeping its argument forms, codes and project), **Escalated warning** (a warning a project's
  `filterwarnings = error` escalates becomes the module's collection error, never a session abort), **Project lookup
  warning**, **Strict validation**, **Invalid arguments in the index** (index collection issues no warning) and
  **Invalid marker notice**. `packages/devkit-docs/pyproject.toml` keeps the `pytest11` entry point; the plugin
  (`packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`) registers `--contract-strict` and
  `contract_strict`; `packages/devkit-dist/pyproject.toml` keeps its marker declaration. `ARCH-05-2-components`,
  `packages/devkit-docs/README.md` and `guides/INSTALL_GUIDE.md` say an invalid marker warns.
- **Retire `[review]` in lockstep**: remove the `review` keyword, status, `--status review`, `RULE_REVIEW_TESTED`
  (`features/documents/`, `features/evidence/`) together with `REVIEW` and `ReviewMalformedNotice`
  (`SPEC_REVIEW_MALFORMED`) in `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py` and
  `packages/devkit-spec/src/devkit_spec/base/errors.py`; remove the matching text of `CAP-DOCS-document-model`
  section 3.6, `CAP-GOV-spec-rules` section 3.18 and `CAP-DOCS-contract-evidence` section 3.4. A `[review]` left in a
  consumer project reads as rule text. Strip the 137 `[review]` markers across `docs/capabilities/` and update
  **Contract marker** and **Rule status** in `docs/steering/glossary.md`.
- **Opt-in links & review simplification**: reposition `@pytest.mark.contract` as an optional link in the `docs` and
  `spec` bundle guidance; delete the evidence step of `spec-sync`, the two P2 items of `reconcile-reviewer`, the
  marker-assertion audit of `spec-review` and the matching sentences of `CAP-DLV-delivery-workflows` rule 15.
  `CAP-DLV-delivery-roles` needs no change (its `reconcile-reviewer` row cites rule 15).
- **Drift-reconciliation fix**: `drift-reconciliation.md` and the unnamed section 3 items of
  `CAP-DLV-drift-reconciliation` stop counting a rule without a counted test as a coverage gap.

### Planning decisions

- Status tokens, review retirement and delivery obligations: `PADR-opt-in-contract-links`. Plugin default, strict
  option and invalid-marker reporting: `PADR-warning-contract-validation`.
- Challenger round 1 (`envelopes/challenger-01.yaml`) folded: the escalation fallback and warning-free index
  collection, the kept argument definitions with name-based cross-references and a renumbering list, the
  `CAP-HARN-agent-guidance` table row, per-process warning counts under `pytest-xdist`, the empty area as `""` in
  JSON, and the consumer note on managed rule tests.
- This repository adds no strict opt-in (the user's answer to `q1`, `envelopes/answer-01.yaml`): a broken marker
  warns here as in any consumer project, and `.github/workflows/ci.yml` and `docs/development/ci-cd.md` stay
  unchanged and outside `boundaries.owns`.
- Retired `--status` values fail with `ARGUMENT_INVALID` rather than acting as aliases: one spelling per fact in an
  agent-facing interface; the `[FIX]` names the replacement.
- `[review]` text becomes ordinary rule text rather than a retired-marker lookalike with a notice.
- The per-area summary prints in every `devkit docs evidence` report, unpaged, as the milestone exit condition asks;
  with an `ID` argument it is usually one line.
- `devkit docs show` returns no `EVIDENCE_MARKER_INVALID`: an invalid argument names no resolvable rule of its
  selection.
- Evidence-source index keys keep failing with `EVIDENCE_SOURCE_FAILED`; whether they degrade to
  `EVIDENCE_MARKER_INVALID` is left to `PROP-external-evidence-source-scoping`.
- Only `CAP-DOCS-contract-evidence` carries planned rules; the other capability changes are removals of text this
  change retires, kept in `target-docs.md` per `capability-writing`, which limits overlap with sibling planned rules.
- `dev_effort` stays `medium`: the change spans three packages and breaks a CLI contract, but each part is mechanical
  once the decisions hold.

### Decisions siblings rely on

- `PROP-external-evidence-source-scoping` and `PROP-active-work-cli-overlay` can rely on: the four status values and
  their order, the four JSON `statuses` keys, `summary.areas` with `{area, rules, statuses}`, the `invalid` list of
  the index format (optional for a source), and `EVIDENCE_MARKER_INVALID` as the warning for an invalid link.
- `PROP-decouple-planned-rule-markers` rewrites `CAP-DOCS-document-model` section 3.6 rules 8-10 and the
  `SPEC_PLANNED_*` bullets of `CAP-GOV-spec-rules` **Planned rule notices**; this proposal removes only the `review`
  parts of the same text. Assumption: its `RULE_PLANNED_LINKED` notice for a bare `[planned]` rule with a counted test
  uses the `linked` token defined here.
- `PROP-living-spec-status-unification` makes every rule of a `status: planned` capability compute `planned`;
  assumption: it extends the first branch of **Link-presence status** without changing the other three values.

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
