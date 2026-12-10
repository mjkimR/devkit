---
id: PLAN-adaptive-kernel-followups
spec: SPEC-adaptive-kernel-followups
---

# Technical Plan: `SPEC-adaptive-kernel-followups` Adaptive kernel follow-ups

## 1. Constitution & Invariant Review

None. `ADR-warning-contract-validation` section 1 records, as context, that only devkit-dist declared the marker at
its time; its outcome clauses govern the plugin, not which package configurations declare the marker, so no ADR is
needed. `ADR-role-worker-subagent` and `ADR-generic-subagents-in-docs-bundle` keep the skill's own delegation for a
child holding commit authority or worktree ownership; only the example naming that case changes.

## 2. Architecture Overview & Impact

- **Builder example (AC-01)**: the exception sentence in the authoring bundle's
  `playbooks/skill-authoring/references/roles.md` and in `CAP-HARN-agent-guidance` names adaptive-dev's implementer
  role on the `implementer` subagent. That role commits only when its brief grants commit authority
  (`CAP-DLV-adaptive-development` role table), and adaptive-dev's delegation names the subagent instead of
  `role-worker`, so it illustrates the exception. The authoring bundle test asserts the new example and that `builder`
  is absent. The bundle text names no document ID, keeping it self-contained.
- **Contract marker (AC-02, AC-03)**: `packages/devkit-core/pyproject.toml` declares
  `contract(*rule_ids): capability rules this test verifies` in `markers`, the same line devkit-dist uses, because the
  smoke foundation stage runs devkit-core tests from built wheels without devkit-docs. Workspace runs keep loading the
  `devkit-contract` plugin, whose registration of the same marker coexists with the ini line as it does for
  devkit-dist, so validation is unchanged. Chosen over a `-o markers=...` override in `tests/e2e/smoke.sh` because the
  declaration then holds for every devkit-core run without devkit-docs, not one script line, and follows the existing
  devkit-dist pattern.
- `CAP-DOCS-contract-evidence#workspace-configuration` names devkit-dist as the only declaring configuration; it is
  rewritten to name devkit-dist and devkit-core, each for its runs without devkit-docs (`just test-dist`, the smoke
  foundation stage), and `test_pytest_configuration.py` asserts that set.
- Design, domain and operations: unaffected. No design or domain document describes the marker declaration or the
  roles example (`rg -n "builder|markers" docs/designs docs/domain docs/operations` finds no statement of either);
  the smoke stage layout is unchanged.

## 6. Verification & Test Plan

- AC-01: `just test devkit packages/devkit/tests/integration/bundles/authoring/test_bundle.py`; reproduction: the
  updated assertion fails before the text changes.
- AC-02: the foundation stage reproduced from built wheels (fails with `'contract' not found in markers` before, exit
  0 after), then `just smoke` end to end.
- AC-03: `just test docs packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`,
  `just test-affected`.
- Final: lint, `just check`, `just test-affected`, `just smoke`, `devkit rules check`, `devkit sync --check`,
  `git diff --check`.
