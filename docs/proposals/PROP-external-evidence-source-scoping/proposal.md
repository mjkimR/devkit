---
id: PROP-external-evidence-source-scoping
title: Add scope-aware graceful external evidence sources and Vitest tag CI
summary: "Route external evidence sources by scope so irrelevant sources are skipped, degrade gracefully with structured advisories when a source is unavailable, and add CI verification for opt-in Vitest contract tags when present."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-opt-in-contract-evidence]
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    - docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    - docs/decisions/
    - docs/development/ci-cd.md
    - docs/development/reference/viewer.md
    - guides/INSTALL_GUIDE.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md
    - packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-viewer/
    - packages/devkit/tests/integration/package/test_viewer_script.py
    - scripts/viewer.sh
    - .devkit/config.toml
    - .devkit/installation.json
    - .github/workflows/ci.yml
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-external-evidence-source-scoping] Add scope-aware graceful external evidence sources and Vitest tag CI

## 1. Background & Hypothesis

External evidence sources configured under `[[tool.docs.evidence.sources]]` currently run unconditionally and fail hard
when unavailable (for example, when Node/frontend dependencies are absent while checking a Python-only capability area).
Meanwhile, frontend Vitest contract tags (32 dual-maintained tags under `packages/devkit-viewer/`) lack a CI check
verifying tag validity when tags are present.

**Hypothesis**: Routing `[[tool.docs.evidence.sources]]` by scope so irrelevant sources are skipped, degrading
gracefully with a deterministic exit code and structured advisory notice when an external source is unavailable, and
verifying opt-in Vitest contract tags in CI when present makes evidence collection reliable and low-friction across
polyglot repositories.

## 2. Technical Spike Questions

- **Q1 (Scope-aware source routing)**: How should `devkit docs evidence` map `--area`, namespace, and document/rule ID
  filters to `[[tool.docs.evidence.sources]]` entries (`CAP-DOCS-namespaces`, `CAP-DOCS-contract-evidence`) so
  irrelevant external sources are skipped cleanly?
- **Q2 (Graceful degradation contract)**: What exact exit code, `--strict` interaction, and structured advisory notice
  code/format apply when a configured external source cannot run or is unavailable—revising
  `ADR-evidence-source-failure` (including clause 3's `.devkit/config.toml` `[worktree]`
  `setup = "just init && just viewer install"` precondition) alongside `ADR-external-evidence-sources` and updating
  `packages/devkit-docs/README.md`?
- **Q3 (Opt-in Vitest tag CI)**: How should frontend Vitest contract tags (`ADR-vitest-rule-tags`,
  `CAP-VIEW-repository-viewer`, `scripts/viewer.sh`, `.github/workflows/ci.yml`) be repositioned as opt-in invariant
  links and verified in CI when tags are present without reintroducing a 100% coverage requirement—given that
  `.github/workflows/ci.yml`'s `viewer` job runs `just init viewer` without installing `devkit-docs`, so CI verification
  against `docs/capabilities/` rule slugs must either run without importing `devkit-docs` in the `viewer` job or run in
  a step with `devkit-docs` available?

## 3. Proposed Design & Impact

- **Scope-aware `[[tool.docs.evidence.sources]]` routing**: Extend source configuration schema and routing in
  `CAP-DOCS-namespaces`, `CAP-DOCS-contract-evidence`, `.devkit/config.toml`, and
  `packages/devkit-docs/src/devkit_docs/features/evidence/` so `--area` and document/rule ID filters run only matching
  external sources.
- **Graceful degradation on source failure**: Replace hard-fail behavior when an external source is unavailable with a
  documented exit code and structured advisory notice—revising `ADR-evidence-source-failure` (including clause 3's
  `.devkit/config.toml` `[worktree]` `setup = "just init && just viewer install"` precondition) alongside
  `ADR-external-evidence-sources` via superseding ADRs under `docs/decisions/`, and updating
  `packages/devkit-docs/README.md`.
- **Opt-in Vitest contract tags & CI check**: Reposition Vitest contract tags in `packages/devkit-viewer/` and
  `CAP-VIEW-repository-viewer` as opt-in invariant links (`ADR-vitest-rule-tags`), and wire CI verification
  (`scripts/viewer.sh`, `.github/workflows/ci.yml`) to validate present Vitest contract tags against
  `docs/capabilities/` rule slugs—either without importing `devkit-docs` in the `viewer` job (which runs
  `just init viewer` without installing `devkit-docs`) or in a step with `devkit-docs` available.

### Planning decisions

The planned rules and `target-docs.md` hold the contract; the PADRs hold the reasons.

- **Q1, scope routing** (`PADR-scoped-evidence-sources`): a source MAY declare `capabilities`, a list of capability
  IDs resolved through the shared resolution. `devkit docs evidence` runs a scoped source only when its selection
  after `ID` arguments and `--area` holds one of them (`--uncovered` and `--status` need statuses, so they never
  narrow routing); `devkit docs show` uses its rule arguments' capabilities. A key outside the scope never counts and
  is reported like an invalid key (code `EVIDENCE_SOURCE_OUT_OF_SCOPE`), so a skip can never hide evidence. An unscoped source and the pytest collection always run. `areas`, `namespaces`
  and a `--source` option were weighed and rejected (no registry for areas, namespaces do not fit global
  capabilities, a caller-chosen source set makes statuses depend on the caller). `CAP-DOCS-namespaces` is unaffected
  (it checks only the `evidence` table shape) and left `boundaries.owns`.
- **Q2, degradation** (`PADR-unavailable-evidence-source`): a source is unavailable when it exits `69` or its bare
  command name is not on `PATH`; the report continues with warning `EVIDENCE_SOURCE_UNAVAILABLE` (exit `0`, `1` under
  `--strict`), and a rule in that source's scope with no counted test and no `planned` or `partial` marker gets no
  status, counts under the always-present `uncollected` and leaves `uncovered` (user decision, q1, over statuses
  computed as if the source had no tests). Any other process or index failure, a path-like command that cannot start
  included, stays `EVIDENCE_SOURCE_FAILED` (exit `2`). The repository's worktree setup becomes `just init` (user
  decision, q2), replacing the user decision of `ADR-evidence-source-failure` clause 3.
- **Source keys** (`PADR-warning-source-keys`): `PROP-opt-in-contract-evidence` makes an invalid pytest marker
  argument the warning `EVIDENCE_MARKER_INVALID` and leaves evidence-source keys to this proposal. Decided: source
  keys degrade too. A key that is not a rule ID, does not resolve or lies outside the source's `capabilities` never
  counts and gets one `EVIDENCE_MARKER_INVALID` per key; `devkit docs evidence` still reports, and no key fails
  `EVIDENCE_SOURCE_FAILED`. Keeping the failure was rejected: a stale frontend tag would block every local report
  while a stale pytest marker only warns. The CI step's `--strict` still fails on it.
- **Q3, Vitest tags** (`PADR-opt-in-vitest-contract-tags`): tags become optional (`MAY`); the CI `viewer` job syncs
  the full workspace (`just init`) and runs `devkit docs evidence` under `--strict` after `just viewer install`, so a
  stale, unresolved or out-of-scope tag or an unavailable source fails CI, and no tag means an empty index that
  passes. A `--source` option for a slim environment, Node in the `workspace` job and a Node-side slug parser were
  rejected.
- **Dependency** `PROP-opt-in-contract-evidence` (in Planning): the planned rules name no test-dependent status token,
  so they hold under its `linked`/`unlinked` tokens and its `review` retirement. Rule "Source key validation" reuses
  its `EVIDENCE_MARKER_INVALID` warning and the optional `invalid` list of its index format, which exist because it
  lands first. Consumer guidance naming `EVIDENCE_SOURCE_FAILED` stays with that proposal (layer separation).
- **Boundary**: added `docs/development/ci-cd.md`, `docs/development/reference/viewer.md`,
  `guides/INSTALL_GUIDE.md` and `packages/devkit/tests/integration/package/test_viewer_script.py`, which describe or
  test what changes; added conditionally (only if they still name `EVIDENCE_SOURCE_FAILED` as a skip cause when
  Development starts) `CAP-DLV-delivery-workflows`, the `spec-sync` skill, the `reconcile-reviewer` role, their
  guidance test and the bundle receipt `.devkit/installation.json`.
- **Challenger round 1** (`envelopes/challenger-01.yaml`): findings 1, 2, 4, 5, 6 and 7 folded; finding 3 settled by
  the answer to q2; finding 8 (a Node older than `engines`) waived: it fails today too, and checking `engines` in `viewer.sh` adds a
  semver parser for a rare host.

### Non-Goals

- **Scope Excluded**: Executing test suites during `devkit docs evidence` collection or storing test-run results in the
  repository.
- **Scope Excluded**: Redesigning the `devkit-viewer` UI or changing computed status token names (handled in
  `PROP-opt-in-contract-evidence`).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr external-evidence-source-scoping "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept external-evidence-source-scoping --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff external-evidence-source-scoping`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-external-evidence-source-scoping --discard` deletes the Planning branch unmerged.
