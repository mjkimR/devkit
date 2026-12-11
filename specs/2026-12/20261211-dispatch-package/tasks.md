---
id: TASKS-dispatch-package
spec: SPEC-dispatch-package
plan: PLAN-dispatch-package
---

# Task Breakdown: `SPEC-dispatch-package` Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness

## Wave 1

- [ ] [T-01] Package `devkit-dispatch` with the `codex` feature (`run`, `resume`, `status`, `fingerprint`), its unit and integration tests on a stub Codex, workspace wiring (the `.devkit/architecture.toml` declaration is orchestrator-owned) and the extended `tool` release variant
  - **_Boundary**: `packages/devkit-dispatch/pyproject.toml`, `packages/devkit-dispatch/README.md`, `packages/devkit-dispatch/src/devkit_dispatch/__init__.py`, `packages/devkit-dispatch/src/devkit_dispatch/features/`, `packages/devkit-dispatch/tests/conftest.py`, `packages/devkit-dispatch/tests/support/`, `packages/devkit-dispatch/tests/unit/`, `packages/devkit-dispatch/tests/integration/features/`, `pyproject.toml`, `uv.lock`, `scripts/_lib.sh`, `scripts/releases/install.py`, `packages/devkit/tests/integration/package/test_selective_releases.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dispatch/tests -q_
  - _Exit-Check: uv run --frozen pytest packages/devkit/tests/integration/package/test_selective_releases.py -q_
  - _Exit-Check: uv run --frozen devkit codex --help_
- [ ] [T-02] Bundle `orchestrate-codex` (Antigravity variant skill and continuation reference) with its manifest and bundle-content test
  - **_Boundary**: `packages/devkit-dispatch/src/devkit_dispatch/bundles/`, `packages/devkit-dispatch/tests/integration/bundles/`
  - _Requirements: AC-15_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dispatch/tests/integration/bundles -q_
- [ ] [T-03] `global_eligible = true` on the essential skills and generic subagents, with an eligibility test
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-essential/tests -q_
- [ ] [T-04] Tool-closure smoke section and install documentation (`README.md`, bundle recommendations, install guide)
  - **_Boundary**: `tests/e2e/smoke.sh`, `tests/e2e/README.md`, `README.md`, `guides/install/bundle-recommendations.md`, `guides/INSTALL_GUIDE.md`
  - _Requirements: AC-17_
  - _Depends-On: none_
  - _Exit-Check: bash -n tests/e2e/smoke.sh_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: just test-dist_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_

## Wave handoffs
