---
id: TASKS-code-cleanup
spec: SPEC-code-cleanup
plan: PLAN-code-cleanup
---

# Task Breakdown: `SPEC-code-cleanup` code-cleanup

Finding IDs refer to `materials/findings.md`. Wave 1 runs one package per task, wave 2 the cross-package items,
waves 3 and 4 the items that also edit `.devkit/architecture.toml` entries (Host-authorized, limited to those
entries; see `PLAN-code-cleanup` section 1).

## Wave 1
- [x] [T-01] devkit-spec in-package findings: SP1, SP2, SP3, SP4, SP5, SP6, SP7, SP8, SP9, SP10, SP11, SP12, SP13, SP14, SP15, SP17, H2, X3 (constants), with their tests
  - **_Boundary**: `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`, `packages/devkit-spec/README.md`
  - _Requirements: AC-01, AC-02, AC-08, AC-09, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-spec_
- [x] [T-02] devkit-docs findings: D1, D2, D4, D6, D7 (devkit-docs copies), D8, D9, D10, D11, D12, with their tests
  - **_Boundary**: `packages/devkit-docs/src/`, `packages/devkit-docs/tests/`, `packages/devkit-docs/README.md`
  - _Requirements: AC-01, AC-02, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs_
- [x] [T-03] devkit-dist findings: DI1, DI2, DI3, DI5 (flag, docs, guide and bundle text), DI6, DI7, DI8, DI9, DI10, with their tests
  - **_Boundary**: `packages/devkit-dist/src/`, `packages/devkit-dist/tests/`, `packages/devkit-dist/README.md`, `docs/development/reference/distribution.md`, `docs/development/reference/host.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `guides/INSTALL_GUIDE.md`, `docs/development/reference/gate.md` (scope extension: the reference row restates the ASSET_FILE_INVALID fix value that DI1 changes to uv run devkit sync), `docs/development/reference/core.md` (scope extension: the reference row restates the ASSET_FILE_INVALID fix value that DI1 changes to uv run devkit sync), `docs/development/reference/rules.md` (scope extension: the reference row restates the ASSET_FILE_INVALID fix value that DI1 changes to uv run devkit sync)
  - _Requirements: AC-01, AC-02, AC-03, AC-07, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-dist_
  - _Exit-Check: just test-dist_
- [x] [T-04] devkit-agt findings: R1, R2, R5, R7, R8, R9 (in-package), R10, A4, A5, A6, A7, A10, A11, H1, X2, with their tests
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/`, `packages/devkit/tests/unit/`, `packages/devkit/tests/integration/`, `packages/devkit/tests/e2e/features/`, `packages/devkit/README.md`, `docs/development/reference/worktree.md`
  - _Requirements: AC-01, AC-02, AC-07, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit_
- [x] [T-05] scripts and devkit-adaptive findings: S1, S2, S4, S5, S6 (alias, recipe text, references), S7, S8, with their tests
  - **_Boundary**: `scripts/`, `justfile`, `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit-adaptive/src/`, `packages/devkit-adaptive/tests/`, `packages/devkit-adaptive/README.md`, `docs/development/reference/exec.md`, `docs/development/reference/adaptive.md`, `tools/devkit-dev/src/devkit_dev/bundle/instructions/testing.md`
  - _Requirements: AC-01, AC-02, AC-04, AC-05, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-adaptive_
  - _Exit-Check: uv run pytest packages/devkit/tests/e2e/package/test_affected_tests.py -q_

## Wave 2
- [x] [T-06] Cross-package names: A2 = SP19 and A9 (public worktree lifecycle and integration service helpers, all callers), D7 (devkit-spec copies), X4 (devkit-spec paging check through the devkit-docs helper)
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/worktree/`, `packages/devkit/src/devkit_agt/features/integration/`, `packages/devkit/tests/`, `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-01, AC-08, AC-09_
  - _Depends-On: T-01, T-02, T-04_
  - _Exit-Check: just test devkit-spec_
  - _Exit-Check: just test devkit worktree_
  - _Exit-Check: just test devkit integration_
- [x] [T-07] Declare direct dependencies (X6 / S3) and refresh the lock
  - **_Boundary**: `packages/devkit-docs/pyproject.toml`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-adaptive/pyproject.toml`, `uv.lock`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` (scope extension: the test pins the exact devkit-adaptive dependency set that decision 7 extends)
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv lock --check_

## Wave 3
- [x] [T-08] One invocation constant (decision 6: X1 with DI9): `devkit_dist.base.invocation`, every importer, the `DEVKIT` copies and their equality tests removed; the orchestrator removes the obsolete `public_modules` entry of `.devkit/architecture.toml` (Host-authorized, decision 6)
  - **_Boundary**: `packages/devkit-dist/src/`, `packages/devkit-dist/tests/`, `packages/devkit/src/`, `packages/devkit/tests/`, `packages/devkit-docs/src/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-06_
  - _Depends-On: T-06_
  - _Exit-Check: just test-affected --base 640cebe0e_

## Wave 4
- [x] [T-09] Public names for D5 (browse helpers) and SP16 (entrypoints option validation in the use case); the orchestrator edits the matching `usecase_exceptions` entries of `.devkit/architecture.toml` (Host-authorized, decision 5)
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-spec/src/devkit_spec/features/entrypoints/`, `packages/devkit-spec/tests/integration/features/entrypoints/`, `packages/devkit-spec/tests/unit/features/entrypoints/`
  - _Requirements: AC-09_
  - _Depends-On: T-08_
  - _Exit-Check: just test devkit-docs_
  - _Exit-Check: just test devkit-spec_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD a4d139547; observed base 640cebe0e; tasks T-01, T-02, T-03, T-04, T-05.

1. Changes by file and task: T-01 devkit-spec (SP1-SP15, SP17, H2, X3; new `devkit_spec/base/branches.py`, `is_sdd_owned` in `base/axes.py`, `NOT_APPLICABLE` in `entrypoints/repositories/bundle.py`, `ReportTemplate` result for SP17). T-02 devkit-docs (D1, D2, D4, D6 `devkit_docs.utils.paging.check_page`, D7 `MILESTONE_*_STATUSES` exported by `devkit_docs.features.documents`, D8-D12). T-03 devkit-dist (DI1-DI3, DI5-DI10; `--effective` removed from the CLI, the distribution and host references, `CAP-DIST-sync-and-transactions`, `guides/INSTALL_GUIDE.md` and the devkit bundle's `consumption.md`). T-04 devkit-agt (R1, R2, R5, R7, R8, R9 in-package, R10, A4-A7, A10, A11, H1, X2). T-05 scripts and devkit-adaptive (S1, S2, S4-S8; `--e2e` removed from `affected_tests.py`, the justfile recipe text, the exec reference and the devkit-dev `testing.md` instruction). Orchestrator: two devkit-agt test expectations in T-04's boundary (`tests/integration/features/rules/cli/test_commands.py`, `tests/integration/features/gate/test_registry_and_runner.py`) now expect DI1's `uv run devkit sync`; AC-03 wording matches Click's message. (sync output) `.devkit/installation.json`.
2. Plan deviations and reasons: R9's cross-feature copies (`compact/cli.py`, `workflow/cli/render.py`) stay: devkit-agt has no shared non-feature module and a new edge is out of scope. D2 kept its only test, which covers kept behavior, through `rules_with_markers`. R8 kept two tests that also cover `prose_lines`, asserting fences through `scan`. SP3 drops the unused `read_worktree_config` call, so the automatic plan-accept path no longer validates `[worktree]` early (decision 2). SP17 validates the slug before resolving `HEAD`. DI1 adds backticks around the command in two host hook messages, like their neighbours.
3. Checks run and results: union inspection found 100 changed paths, all inside the admitted boundaries (union-only inspection cannot attribute a sibling edit within an admitted file); `just lint-check` exit 0; `just check` exit 0; `uv run devkit sync` (3 changes, one tracked); `just test-affected --base 640cebe0e` mode=full 7844 passed, 4 skipped; `just test-affected --base 640cebe0e --tier e2e` 438 passed, 13 skipped; `just test-dist` 1394 passed. The per-task exit checks are covered by those full runs.
4. Remaining issues: the devkit-spec e2e fake `capture_setup(..., before_step=None)` in `tests/e2e/features/delivery/test_integration.py` keeps a dead keyword (T-06 removes it). X4's message unification is decided in wave 2.
5. Next-wave inputs, disposition and any user question: release T-06 and T-07. T-06 uses `devkit_docs.utils.paging.check_page` (X4) and the facade's `MILESTONE_*` names (D7 copies in `proposals/usecases/scaffold.py`, `governance/usecases/hygiene.py`). No user question.

### Wave 2 / attempt 1 — green

Starting HEAD 12124b0dd; observed base 640cebe0e; tasks T-06, T-07.

1. Changes by file and task: T-06 (leaf) A2 = SP19: worktree `lifecycle` helpers become public (`check_deletable`, `clean`, `created`, `marked_path`, `query`, `find_entry`, `is_merged`, `prepare_worktree`) and `IntegrationService` helpers become public (`prepare_request`, `compose_execute`, `context`, `finalized`, `run_cleanup`, class `Record`); callers in `planning.py`, `pull_request.py`, devkit-spec `native_plan_accept.py` and `native_handoff.py` and their tests follow. A9 explicit tuple in `planning.py`. D7 devkit-spec copies in `scaffold.py` and `hygiene.py` use `MILESTONE_ARCHIVED_STATUSES`. X4 `entrypoints/cli/commands.py` calls `check_page(limit, offset, item="document")`. H1 leftover keyword removed from the devkit-spec e2e fake. T-07 (orchestrator) `devkit-docs`, `devkit-spec` and `devkit-adaptive` declare `devkit-advisory==0.1.6` and `devkit-dist==0.1.6` with workspace sources; devkit-adaptive's `dev` group (only `devkit-dist`) is folded into the runtime dependencies; `uv.lock` refreshed; the exact-dependency test of devkit-adaptive extended (recorded scope extension).
2. Plan deviations and reasons: `IntegrationService.prepare(branch, route)` keeps its exact public signature (a contract test pins it), so the former `_prepare` became `prepare_request` instead of merging. `_find`, `_merged` and `_prepare` got `find_entry`, `is_merged` and `prepare_worktree` to avoid clashing with existing public names. X4's message and fix now read as the shared helper's (`--limit N --offset M: must not be negative`); class, code, targets and exit are unchanged.
3. Checks run and results: union inspection found only T-06 and T-07 paths; `just lint-check` exit 0; `just check` exit 0; `uv lock --check` exit 0; `just test-affected --base 12124b0dd --tier all` 8281 passed, 17 skipped, 1 failed (`test_distribution_declares_runtime_and_command_entrypoint`, the pinned dependency set), fixed and rerun: 15 passed.
4. Remaining issues: none.
5. Next-wave inputs, disposition and any user question: release T-08 (decision 6), then T-09. The orchestrator edits the Host-authorized `.devkit/architecture.toml` entries. No user question.

### Wave 3 / attempt 1 — green

Starting HEAD 6ce02447c; observed base 640cebe0e; task T-08.

1. Changes by file and task: T-08 (executed serially by the orchestrator, no leaf) moved `devkit_dist/features/project/models/invocation.py` to `devkit_dist/base/invocation.py` unchanged; rewrote the 51 importers across devkit-dist, devkit-agt, devkit-docs and devkit-spec (src and tests); removed `DEVKIT = "uv run devkit"` from `devkit_docs.base.errors` and `devkit_spec.base.errors`, whose users import `AGENT_INVOCATION as DEVKIT` from `devkit_dist.base.invocation`; deleted the two `test_the_agent_invocation_matches_devkit_dist` equality tests. Orchestrator, Host-authorized: removed the `devkit_dist.features.project.models.invocation` entry from `public_modules` in `.devkit/architecture.toml`; a `base` module needs no public entry, so none was added.
2. Plan deviations and reasons: none; the `as DEVKIT` alias keeps the existing name in f-strings as the plan allows.
3. Checks run and results: `just lint-check` exit 0; `just check` exit 0; `just test-affected --base 6ce02447c --tier all` mode=full 8280 passed, 17 skipped. Only one `AGENT_INVOCATION =` definition remains, and no reference to the old module outside history.
4. Remaining issues: none.
5. Next-wave inputs, disposition and any user question: release T-09. No user question.

### Wave 4 / attempt 1 — green

Starting HEAD b3ffd0c89; observed base 640cebe0e; task T-09.

1. Changes by file and task: T-09 (executed serially by the orchestrator) D5: `browse.py` helpers `proposal_fields`, `feedback_fields`, `shown_status` and `overlay_fields` lose their underscore and `documents/cli/commands.py` imports the public names. SP16: `DeriveEntrypointsUseCase.execute` takes `every` and validates the option combination itself; `entrypoints/cli/commands.py` no longer imports `_check_options`. Orchestrator, Host-authorized: the four browse `usecase_exceptions` targets in `.devkit/architecture.toml` name the public helpers, and the `_check_options` exception is removed.
2. Plan deviations and reasons: the option check now runs inside the use case, after the CLI's paging check and workspace resolution, so an input that is wrong in several ways reports the paging or workspace error first; each single error is unchanged.
3. Checks run and results: `uv run devkit rules check` 0 errors; `just lint-check` exit 0; `just check` exit 0; `just test-affected --base b3ffd0c89 --tier all` 3770 passed.
4. Remaining issues: none.
5. Next-wave inputs, disposition and any user question: all waves released; next is review. No user question.
