---
id: TASKS-dispatch-package
spec: SPEC-dispatch-package
plan: PLAN-dispatch-package
---

# Task Breakdown: `SPEC-dispatch-package` Cross-Agent Codex Dispatch Package and Global Tool Cutover Readiness

## Wave 1

- [x] [T-01] Package `devkit-dispatch` with the `codex` feature (`run`, `resume`, `status`, `fingerprint`), its unit and integration tests on a stub Codex, workspace wiring (the `.devkit/architecture.toml` declaration is orchestrator-owned) and the extended `tool` release variant
  - **_Boundary**: `packages/devkit-dispatch/pyproject.toml`, `packages/devkit-dispatch/README.md`, `packages/devkit-dispatch/src/devkit_dispatch/__init__.py`, `packages/devkit-dispatch/src/devkit_dispatch/features/`, `packages/devkit-dispatch/tests/conftest.py`, `packages/devkit-dispatch/tests/support/`, `packages/devkit-dispatch/tests/unit/`, `packages/devkit-dispatch/tests/integration/features/`, `pyproject.toml`, `uv.lock`, `scripts/_lib.sh`, `scripts/releases/install.py`, `packages/devkit/tests/integration/package/test_selective_releases.py`, `.devkit/architecture.toml` (scope extension: Host-accepted declaration of the devkit_dispatch package and its codex feature that AC-14 requires for the rules check), `packages/devkit/tests/integration/package/test_agent_output_contract.py` (scope extension: adds devkit_dispatch to the advisory class and source scans so the fix and directive checks cover the CODEX_ advisories of AC-12)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dispatch/tests -q_
  - _Exit-Check: uv run --frozen pytest packages/devkit/tests/integration/package/test_selective_releases.py -q_
  - _Exit-Check: uv run --frozen devkit codex --help_
- [x] [T-02] Bundle `orchestrate-codex` (Antigravity variant skill and continuation reference) with its manifest and bundle-content test
  - **_Boundary**: `packages/devkit-dispatch/src/devkit_dispatch/bundles/`, `packages/devkit-dispatch/tests/integration/bundles/`, `tools/devkit-dev/tests/integration/test_bundle_citations.py` (scope extension: Host-granted addition of devkit_dispatch.bundles to the SHIPPING list so the shipped orchestrate-codex bundle of AC-15 is citation-scanned), `docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md` (scope extension: Host-granted reference repair rewriting the planned CAP-DLV-codex-dispatch citations to the written rule IDs behind the global tool invocation of AC-15, with no decision change)
  - _Requirements: AC-15_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dispatch/tests/integration/bundles -q_
- [x] [T-03] `global_eligible = true` on the essential skills and generic subagents, with an eligibility test
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`, `docs/decisions/2026-12/20261211-dist-global-scope-root.md` (scope extension: Host-granted reference repair rewriting the rule-draft citations to the written CAP-DIST-global-scope rule IDs that the global eligibility of AC-16 relies on, with no decision change), `packages/devkit-essential/README.md` (scope extension: reference repair of the stale proposal-ID citation to SPEC-dispatch-package in the passage on essential skills at global scope that AC-16 marks eligible)
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-essential/tests -q_
- [x] [T-04] Tool-closure smoke section and install documentation (`README.md`, bundle recommendations, install guide)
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

### Wave 1 / attempt 2 — green

Starting HEAD `e1df57c36`, observed base `88405654b77388a1a877c027125449efe2a36b4b`, tasks T-01, T-02, T-03, T-04.

1. Changes by file and task:
   - T-02: `tools/devkit-dev/tests/integration/test_bundle_citations.py` imports `devkit_dispatch.bundles` and adds it to `SHIPPING` (Host grant, scope extension on T-02); `tools/devkit-dev` imports `devkit_dispatch` in the workspace test environment.
   - T-01, T-02: scope-extension annotations for `.devkit/architecture.toml` (T-01, Host-accepted) and `docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md` (T-02, reference repair at `living-spec-draft`).
2. Plan deviations and reasons: none beyond attempt 1.
3. Checks: `uv run --frozen pytest tools/devkit-dev/tests/integration/test_bundle_citations.py -q` 3 passed; `just test-affected` (mode=full, reason `packages/devkit-dispatch/pyproject.toml`) 8747 passed, 4 skipped. The other checks of attempt 1 are unaffected by a test-only change.
4. Remaining issues: the attempt 1 failure is cleared by T-02's scope extension; none open.
5. Next-wave inputs, disposition: final declared wave, green; review-refine follows.

### Wave 1 / attempt 3 — green

Starting HEAD `ab1b0a205`, observed base `88405654b77388a1a877c027125449efe2a36b4b`, tasks T-01, T-02, T-04 (review-refine fixes; final state at `62d9b4d0b`).

1. Changes by file and task:
   - T-01: `features/codex/repositories/` (state, process, fingerprint, models_cache, raw_log moved or split out of `services/`), `services/stream.py` (failed items are work; only `error` and `turn.failed` are error events, bounded; narrower quota and auth wording), `repositories/process.py` (SIGTERM/SIGHUP stop the Codex group; the try follows the start), `repositories/raw_log.py` (no symlink follow), `services/arguments.py` (timeout cap), `models/errors.py`, tests and stub modes; `packages/devkit/tests/integration/package/test_agent_output_contract.py` (scope extension).
   - T-02: `orchestrate-codex` `SKILL.md` install command names the whole tool closure; bundle test pins it.
2. Plan deviations and reasons: the `repositories` layer (plan.md D1 note, `ARCH-05-2-components` §1.2); the writer lock stays close-on-exec in the devkit process (review-02 #1), so `SIGKILL` of devkit leaves Codex running unlocked, documented in the dispatch reference.
3. Checks on the final tree: `just lint-check` pass; `just check` pass; `devkit rules check` 0 errors; `devkit sync --check` pass; `just test-dist` 1451 passed; `just smoke` pass; `just test-affected` (mode=full) 8759 passed, 4 skipped.
4. Remaining issues: none in scope; `FB-dispatch-adr-global-advisory-exception` and `FB-global-scope-adr-follow-up` item 2 carry the ADR decision-text follow-up.
5. Next-wave inputs, disposition: final declared wave, green.

