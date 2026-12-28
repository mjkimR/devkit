---
id: PLAN-maintenance-sweep
spec: SPEC-maintenance-sweep
---

# Technical Plan: `SPEC-maintenance-sweep` Consolidate maintenance playbooks into a checklist sweep

## 1. Architecture Overview & Impact

- Target Area: the `maintenance` bundle of `devkit-catalog` (content only, no Python source), its catalog tests, two
  spec bundle references and their tests, one `devkit` e2e fixture path and the Living Spec.
- No package, feature or layer is added; no feature edge changes (`.devkit/architecture.toml` untouched).
- Agent assets: the new playbook follows `agent-asset-writing` and the `skill-authoring` router structure;
  `RULE-skill-document-size` (12288 bytes per file) bounds each file.
- Design and domain impact: none; no formal DESIGN, DOMAIN or OPS document describes the maintenance playbooks
  (`devkit docs list design`, `domain`, `operations` show none for this area). Operations impact: none.

## 2. Component Breakdown & Interface Contracts

### 2.1 Playbook `maintenance/sweep`

| File | Source material | Holds |
| --- | --- | --- |
| `SKILL.md` | the five entry files | entry gate, constraints, start (areas, scope, intake record), run order, routing table, per-area flow (find, verify, classify), finding format and priorities, decision round with disposition table, routing of agreed findings, report and completion |
| `references/refactor.md` | `review-refactor/references/criteria.md` | review questions (code, guidance, CLI), consolidation, reduction grounds, preservation evidence, helper placement |
| `references/performance.md` | `performance-pass` measurement, profiling, candidates, changes §4 | measurement protocol, attribution traps, candidate record, classification, differential inputs, per-change evidence |
| `references/tests.md` | `test-management` SKILL constraints, `assessment.md`, `pytest.md`, `execution.md` §1-2 criteria | native contract, resource inspection, execution groups and ownership, findings, comparable evidence, pytest items |
| `references/docs-drift.md` | `drift-reconciliation.md` | scope, general comparison items, conditional docs/spec items, classification of which side changes |

- Run order: refactor, performance, tests, docs drift (later areas see what earlier areas proposed to remove).
- Priorities: `P1` correctness, safety, measured cost or misleading drift; `P2` maintenance cost with a clear payoff;
  `P3` nitpick, counted in coverage and not presented.
- Dispositions: change (behavior preserved), contract change, defer, keep; one decision round per run.
- Application: one directive routing agreed findings through the repository's development workflow (`/spec` when the
  spec bundle is installed). Removed: `review-refactor/references/applying.md`, `performance-pass/references/changes.md`
  (its differential input list moves into `performance.md`), the procedural parts of `test-management/references/execution.md`.
- `bundle.toml`: one asset `sweep`, `default_preset = "all"`, no `[presets.*]`. Version stays `0.1.6` (release-owned).

### 2.2 Coupled assets and tests

- `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`: maintenance section reduced to the bundle
  shape and deployment (AC-01).
- `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py` (new, replaces
  `test_drift_reconciliation_playbook.py`): AC-02 to AC-08.
- `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py`: reads `references/tests.md`.
- Spec bundle `skills/spec/references/milestone-completion.md` and `classification.md` with
  `test_milestone_completion_guidance.py` and `test_playbook_discovery_guidance.py` (AC-09).
- `packages/devkit/tests/e2e/package/test_affected_tests.py`: the weekly-report fixture path becomes
  `playbooks/sweep/SKILL.md`, still read by `test_playbook_discovery_guidance.py`.
- `packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py`: drop the three retired contract marks.
- `packages/devkit-catalog/README.md`, `guides/install/bundle-recommendations.md`.

### 2.3 Living Spec

- New CAP-DLV-maintenance-sweep (`docs/capabilities/delivery/`), UC-run-a-maintenance-sweep
  (`docs/usecases/governance/`), ADR-maintenance-sweep (`docs/decisions/2026-12/20261210-maintenance-sweep.md`).
- Retire and move to `docs/_archive/` with `git mv`: `CAP-DLV-drift-reconciliation`, `CAP-DLV-weekly-report`,
  `CAP-DLV-review-refactor`, `CAP-DLV-performance-pass`, `CAP-DLV-test-management`, `UC-assess-test-management`,
  `UC-inspect-weekly-repository-progress`, `UC-publish-a-weekly-report`, `UC-reconcile-living-spec-drift`,
  `UC-review-and-refactor-accumulated-slop`, `UC-speed-up-selected-slow-operations`.
- `ADR-review-refactor-application`, `ADR-performance-pass`: `status: superseded`, `superseded_by:
  ADR-maintenance-sweep`. `ADR-mcp-runtime-and-shared-artifacts`: partial pointer for the weekly report clauses.
  `ADR-verification-execution-ownership`: re-trace its client-recommendation clause to the new capability (reference
  repair, decision unchanged).
- Current references updated: `ARCH-04-delivery-strategy`, `ARCH-05-2-components`, `CAP-DLV-delivery-workflows`,
  `CAP-DLV-sdd-baseline-adoption`, `CAP-DIST-content-packages`, `CAP-DIST-context-and-playbooks`,
  `CAP-HARN-agent-guidance`, `CAP-HARN-command-design`, `CAP-TRACE-code-entrypoints`,
  the Living Spec status simplification milestone, `UC-keep-the-living-spec-consistent`, `docs/steering/glossary.md`
  (drop the weekly-report "Publication destination" row).

## 3. Verification & Test Plan

- `uv run pytest packages/devkit-catalog/tests/integration/bundles packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
- `uv run pytest packages/devkit/tests/e2e/package/test_affected_tests.py -k "measured_miss or read_discovery"`
- `uv run devkit rules check` and `uv run devkit rules check --phase hygiene packages/devkit-catalog/src/devkit_catalog/maintenance`
- `just lint-check`, `just check`, `just test-affected`, `uv run devkit sync --check`, `git diff --check`
- Size: `wc -c` of the playbook files (AC-08, also asserted by the test).
