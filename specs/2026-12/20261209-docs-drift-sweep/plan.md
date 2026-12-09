---
id: PLAN-docs-drift-sweep
spec: SPEC-docs-drift-sweep
---

# Technical Plan: `SPEC-docs-drift-sweep` Documentation drift cleanup from the code-sweep docs audit

## 1. Constitution & Invariant Review

- No architecture `MUST` changes. The architecture edits (`ARCH-08-cross-cutting`, `ARCH-06-runtime-view`,
  `ARCH-05-3-command-plugins`, `ARCH-05-1-containers`, `ARCH-05-2-components`) restate the code under the Host's Tier A
  grant.
- Q-A changes a package dependency that `ADR-repository-viewer` gave a rationale for ("depending on `devkit-agt` for
  `devkit_dist.adapters.cli`"). That ADR is already `superseded` by `ADR-internal-repository-viewer`, whose
  distribution clauses name no harness dependency, so no in-force clause changes. Under `decision-writing` a second
  `supersedes` on a superseded ADR is not available and no existing ADR may be edited, so the new decision
  (`docs/decisions/2026-12/20261209-viewer-without-harness-dependency.md`) records the dependency choice and states that
  the old rationale no longer holds, with no `supersedes` field.
- `CAP-VIEW-repository-viewer` §4.1 Ordering changes with G8/G9 (Decision 2); the rule stays a `MUST` with the producer
  vocabularies.

## 2. Architecture Overview & Impact

- **Documents and agent assets** (every finding except G8, G9 and Q-A): edit the drifted lines only. Each cross-batch
  group uses one wording in every file:
  - shared entry-point group `devkit.shared.adapters` (R2, K2); host entry-point group `devkit.host.handlers` (R3, H6);
  - harness mounts `exec`, `rules`, `workflow`, `gate`, `worktree`, `generated`, `integration`, `run` and `maintenance`
    in `HARNESS_COMMANDS` order (A6, A8, H1, R10, X2, X3);
  - the maintenance bundle's five playbooks (`drift-reconciliation`, `review-refactor`, `weekly-report`,
    `performance-pass`, `test-management`) and its `testing` preset (H2, R9), as the catalog README already states;
  - `devkit-agt`'s reserved configuration tables `gates`, `maintenance`, `workflow` and `worktree` (R6, H3, X4);
  - the rule count agrees with `CAP-DOCS-document-model` (G1).
- **Help strings, comments and docstrings** (D4, W4 with U3, X2, X4, H5): text only.
- **Viewer dashboard** (G8, G9): `PROPOSAL_STATUS_ORDER`, the active filter and the badge class use `reviewing`;
  `FEEDBACK_SEVERITY_ORDER` is critical, blocked, workaround, noise, and a missing severity becomes `unknown`
  (sorted after the known ones). The committed page build is regenerated with `devkit generated regen` at the
  orchestrator.
- **Viewer dependency** (Q-A): remove `devkit-agt` from `[project].dependencies` and `[tool.uv.sources]` in
  `packages/devkit-viewer/pyproject.toml`; relock once and `uv sync`. `scripts/releases/install.py` resolves the
  `viewer` variant's closure from wheel metadata, and its test fixture asserts nothing about the viewer closure, so it
  needs no change.
- **Skipped by decision**: B2 (refuted); U3 is handled as W4; the non-goal items stay report-only.

## 3. Verification & Test Plan

- Each task's `_Exit-Check:`; then, on the final tree: `just lint-check`, `just check`,
  `uv run --frozen devkit sync --check`, `uv run --frozen devkit generated check`, `uv run --frozen devkit rules check`,
  `uv run --frozen devkit rules check --ci --base 09c091a33`, `just viewer test` and the `[FRONTEND_CHECK: ...]`
  command, `just test-affected --base 09c091a33` (full-mode fallback kept), `just test-dist`, `just rules-test`,
  `uv lock --check`.
- The docs-drift mechanical checks on every touched document: links resolve, and every cited command, flag, code and
  path exists.
