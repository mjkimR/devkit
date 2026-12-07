---
id: TASKS-remove-mcp
spec: SPEC-remove-mcp
plan: PLAN-remove-mcp
---

# Task Breakdown: `SPEC-remove-mcp` Remove the MCP surface

## Wave 1
- [x] [T-01] Delete the devkit-mcp package and its packaging, tooling and repository-level tests
  - **_Boundary**: `packages/devkit-mcp/`, `pyproject.toml`, `uv.lock`, `packages/devkit/pyproject.toml`, `scripts/_lib.sh`, `scripts/module.sh`, `scripts/affected_tests.py`, `scripts/releases/install.py`, `tests/e2e/`, `tools/devkit-dev/`, `packages/devkit/tests/integration/package/`, `packages/devkit/tests/e2e/package/`, `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` (scope extension: the test counts the workspace pytest configurations, which the devkit-mcp deletion reduces from ten to nine)
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv lock --check_
  - _Exit-Check: uv run pytest packages/devkit/tests/integration/package/test_lockstep.py packages/devkit/tests/integration/package/test_selective_releases.py packages/devkit/tests/integration/package/test_layering.py tools/devkit-dev/src packages/devkit/tests/e2e/package/test_affected_tests.py -q -p no:randomly_

## Wave 2
- [x] [T-02] Remove MCP registration, configuration, execution binding and transport contracts from devkit-dist and devkit-core
  - **_Boundary**: `packages/devkit-dist/`, `packages/devkit-core/`, `packages/devkit-advisory/src/devkit/advisory/error.py`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-dist packages/devkit-core -q -p no:randomly_
  - _Exit-Check: uv run pytest tools/devkit-dev/tests packages/devkit/tests/integration/package/test_agent_output_contract.py -q -p no:randomly_
- [x] [T-03] Remove MCP guard calls, registration sync and MCP text from devkit-agt and devkit-spec
  - **_Boundary**: `packages/devkit/src/`, `packages/devkit/README.md`, `packages/devkit/tests/integration/features/`, `packages/devkit/tests/e2e/features/`, `packages/devkit-spec/`, `packages/devkit-viewer/README.md`, `docs/designs/delivery/DESIGN-proposal-handoff/design.md` (scope extension: DESIGN-proposal-handoff section 5 restates the before_registration guard call that this task removes from native_handoff)
  - _Requirements: AC-05, AC-06, AC-07_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit/tests/integration/features packages/devkit-spec/tests/integration -q_
- [x] [T-04] Retire and rewrite MCP capabilities, use cases and operations; record the superseding ADR
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/operations/`, `docs/steering/glossary.md`, `docs/decisions/`, `docs/_archive/capabilities/`, `docs/_archive/operations/`
  - _Requirements: AC-08_
  - _Depends-On: T-01_
  - _Exit-Check: uv run devkit rules check docs_
- [x] [T-05] Rewrite architecture, development references, guides and repository documents without MCP
  - **_Boundary**: `docs/architecture/`, `docs/development/`, `guides/`, `README.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run devkit rules check docs/architecture docs/development_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 3fb8a0abd, observed base 89d5fe4d2, tasks T-01 (leaf implementer); `.devkit/architecture.toml` by the
orchestrator.

1. Changes: T-01 deleted `packages/devkit-mcp/` and `tests/e2e/smoke_mcp.py`; edited `pyproject.toml`,
   `packages/devkit/pyproject.toml`, `uv.lock` (`uv lock`), `scripts/_lib.sh`, `scripts/module.sh`,
   `scripts/affected_tests.py`, `scripts/releases/install.py`, `tests/e2e/smoke.sh`, `tests/e2e/smoke_integration.py`,
   `tests/e2e/README.md`, `tools/devkit-dev/` (architecture and use-case-boundary layer sets, instructions, guide,
   README, rule tests), `packages/devkit/tests/integration/package/` (lockstep, selective releases, layering, agent
   output contract) and `packages/devkit/tests/e2e/package/test_affected_tests.py`. Orchestrator removed the
   `devkit_mcp` package entry, its import and use-case exceptions, the `devkit_dist.features.shared.mcp` exceptions
   and the public `invocation` and `registrations` modules from `.devkit/architecture.toml`. Orchestrator `devkit sync`
   after the `devkit-dev` bundle change wrote `.devkit/installation.json` (sync output).
2. Deviations: the leaf ran `git rm` and `uv lock` at the orchestrator's request. The repository-architecture and
   agent-output-contract tests moved from the T-01 exit to T-02: they fail until T-02 deletes
   `devkit_dist.features.shared.mcp`, the `devkit mcp` stand-in and the `invocation`/`registrations` modules.
3. Checks: `uv lock --check` pass; after `uv sync`, `uv run pytest` over lockstep, selective releases, layering,
   `tools/devkit-dev/src` and the affected-tests e2e: 247 passed. `ruff`/`pyright` on touched files clean (leaf).
4. Remaining: `just smoke` not run (wheel build; final tree).
5. Next-wave inputs: the venv is synced without `devkit-mcp`; T-02 to T-05 released.

### Wave 2 / attempt 1 — green

Starting HEAD 3fb8a0abd with the uncommitted wave 1 tree (see deviation 1), observed base 89d5fe4d2, tasks T-02,
T-03, T-04 and T-05, each a separate implementer leaf in the shared checkout; `AGENTS.md`, the integration
capability ID repair and the configuration-count test by the orchestrator.

1. Changes:
   - T-02: deleted `devkit_core/base/mcp.py`, `devkit_dist/features/shared/mcp.py`,
     `devkit_dist/features/host/usecases/registrations.py`, both `invocation` modules and
     `tests/integration/features/host/test_mcp_onboarding.py`; added `devkit_dist/features/host/services/project.py`
     (`require_project`, moved unchanged); removed the `devkit.host.services` entry point, the `devkit mcp` stand-in,
     `--registrations-only`, the registration step and notices, `mcp` from the accepted configuration keys, the guard
     calls and `InvocationBinding`; renamed the shared lock to `devkit-shared.lock`; tests for AC-02, AC-03 and AC-04.
   - T-03: removed guard calls and the registrations-only sync from worktree lifecycle, integration and spec handoff;
     `spec-orchestrate` names only `devkit shared put|get|list`; README text; MCP-only tests deleted or rewritten.
   - T-04: retired CAP-MCP-runtime-registration and OPS-mcp-runtime-refusals to `docs/_archive/`; wrote
     `ADR-remove-mcp-surface` with "Supersedes in part" statements for `ADR-mcp-runtime-and-shared-artifacts`,
     `ADR-package-ownership-and-release-version`, `ADR-configuration-language-and-rendering` and
     `ADR-local-and-pull-request-integration` and the matching pointer lines; rewrote the affected capabilities, use
     cases and glossary.
   - T-05: rewrote the architecture documents, development references, guides and `README.md`; deleted
     `guides/install/mcp.md`; added the stale-entry upgrade note to `guides/INSTALL_GUIDE.md`.
   - Orchestrator: `AGENTS.md` layer, import and package lists; `uv sync` and `devkit sync` (sync outputs:
     `.devkit/installation.json`); `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`
     (T-01 scope extension).
2. Deviations:
   1. The wave 1 commit was refused by the commit gate: the repository-wide architecture rule fails until T-02
      deletes the dist MCP modules, so wave 1 was released uncommitted and both waves are committed together.
   2. T-04 and T-03 renamed CAP-INT-mcp-services to CAP-INT-scoped-cli-integration as briefed; the rename made open
      feedback records under `specs/` (outside the write scope) cite an alias, which `RULE-document-reference`
      rejects. The orchestrator restored the original ID in every file (`SPEC-remove-mcp` Assumption 3); the
      document keeps its title and loses only its MCP-only paragraph.
   3. Leaves ran `git rm`/`git mv` as briefed; T-04 also unstaged one of its own files with `git reset -- <file>`.
   4. Union inspection cannot attribute an edit one leaf made in a sibling's path; every changed path lies inside the
      admitted union.
3. Checks on the final combined tree: `just lint-check` pass; `just check` pass (pyright 0 errors);
   `uv lock --check` pass; `uv run devkit sync --check` OK; `uv run devkit rules check` 0 errors;
   `just test-affected --base 89d5fe4d2` (mode=full): 7841 passed, 1 failed
   (`test_the_scan_finds_the_ten_configurations`, a count the package deletion reduces) — fixed, rerun 4 passed;
   `just test-dist` 1391 passed; `pytest packages/devkit/tests/e2e/features packages/devkit-spec/tests/e2e` 275 passed.
4. Remaining: `just smoke` not run (wheel build; the consumer smoke runs in CI); stale MCP entries in existing
   clones are not removed (follow-up).
5. Next-wave inputs: none; review follows.

