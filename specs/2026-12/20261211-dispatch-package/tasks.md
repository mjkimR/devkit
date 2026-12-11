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
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`, `docs/decisions/2026-12/20261211-dist-global-scope-root.md` (scope extension: Host-granted reference repair rewriting the rule-draft citations to the written CAP-DIST-global-scope rule IDs that the global eligibility of AC-16 relies on, with no decision change), `packages/devkit-essential/README.md` (scope extension: reference repair of the stale proposal-ID citation to SPEC-dispatch-package in the passage on essential skills at global scope that AC-16 marks eligible)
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

### Wave 1 / attempt 1 — held

Starting HEAD `3756cb398054869271ba147ae099c4730d4e2a0c`, observed base `88405654b77388a1a877c027125449efe2a36b4b`, tasks T-01, T-02, T-03, T-04.

1. Changes by file and task:
   - T-01: `packages/devkit-dispatch/` (pyproject, README, `features/codex/` models, services, usecases, cli; tests `conftest.py`, `support/dispatchsupport/`, `unit/features/codex/`, `integration/features/codex/`), root `pyproject.toml`, `uv.lock`, `scripts/_lib.sh`, `scripts/releases/install.py`, `packages/devkit/tests/integration/package/test_selective_releases.py`.
   - T-02: `packages/devkit-dispatch/src/devkit_dispatch/bundles/` (`orchestrate_codex` manifest, Antigravity variant `SKILL.md`, `references/continue.md`), `packages/devkit-dispatch/tests/integration/bundles/orchestrate_codex/`.
   - T-03: essential `bundle.toml`, `test_global_eligibility.py`; scope extensions `docs/decisions/2026-12/20261211-dist-global-scope-root.md` (Host-granted rule-ID repair) and `packages/devkit-essential/README.md` (stale proposal-ID citation).
   - T-04: `tests/e2e/smoke.sh`, `tests/e2e/README.md`, `README.md`, `guides/install/bundle-recommendations.md`; `guides/INSTALL_GUIDE.md` (stale proposal-ID citation only).
   - Orchestrator: `.devkit/architecture.toml` (`devkit_dispatch` declaration); `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: new code `CODEX_STATE_INVALID` for an unusable state directory (not a run failure); fingerprint reads the unstaged diff with `git diff-files` because `git diff` rewrites the index even with `--no-optional-locks`; timeout is classified before quota and authentication; writer lock files are never removed (removal would admit two writers); bundle `default_preset = "all"` so `devkit add orchestrate-codex` works without a preset.
3. Checks: `just lint-check` pass; `just check` pass; `uv run devkit rules check` 0 errors; `uv run devkit sync --check` pass; `bash -n tests/e2e/smoke.sh` pass; `just smoke` pass (tool closure serves `devkit codex --help` outside a project, lists `orchestrate-codex`); `just test-dist` 1451 passed; `just test-affected` (mode=full) 8746 passed, 4 skipped, 1 failed: `tools/devkit-dev/tests/integration/test_bundle_citations.py::test_every_shipped_bundle_is_scanned`.
4. Remaining issues: the failing test needs `devkit_dispatch.bundles` added to its `SHIPPING` list; the file is outside the Development write scope (`tools/` is not admitted), clearing task `unassigned` until the Host grants the path.
5. Next-wave inputs, disposition: held; no release. After the grant, add the import and `SHIPPING` entry, rerun `just test-affected`, record attempt 2 `green` and check off T-01 to T-04.
