---
id: PROP-external-evidence-source-scoping
title: Add scope-aware graceful external evidence sources and Vitest tag CI
summary: "Route external evidence sources by scope so irrelevant sources are skipped, degrade gracefully with structured advisories when a source is unavailable, and add CI verification for opt-in Vitest contract tags when present."
status: draft                         # draft | reviewing | accepted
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
    - docs/capabilities/documents/CAP-DOCS-namespaces.md
    - docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    - docs/decisions/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-viewer/
    - scripts/viewer.sh
    - .devkit/config.toml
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
