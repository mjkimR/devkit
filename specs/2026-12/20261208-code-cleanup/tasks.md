---
id: TASKS-code-cleanup
spec: SPEC-code-cleanup
plan: PLAN-code-cleanup
---

# Task Breakdown: `SPEC-code-cleanup` code-cleanup

Finding IDs refer to `materials/findings.md`. Wave 1 runs one package per task, wave 2 the cross-package items,
waves 3 and 4 the items that also need `.devkit/architecture.toml` entries (held until the Host authorizes them; see
`PLAN-code-cleanup` section 1).

## Wave 1
- [ ] [T-01] devkit-spec in-package findings: SP1, SP2, SP3, SP4, SP5, SP6, SP7, SP8, SP9, SP10, SP11, SP12, SP13, SP14, SP15, SP17, H2, X3 (constants), with their tests
  - **_Boundary**: `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`, `packages/devkit-spec/README.md`
  - _Requirements: AC-01, AC-02, AC-08, AC-09, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-spec_
- [ ] [T-02] devkit-docs findings: D1, D2, D4, D6, D7 (devkit-docs copies), D8, D9, D10, D11, D12, with their tests
  - **_Boundary**: `packages/devkit-docs/src/`, `packages/devkit-docs/tests/`, `packages/devkit-docs/README.md`
  - _Requirements: AC-01, AC-02, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs_
- [ ] [T-03] devkit-dist findings: DI1, DI2, DI3, DI5 (flag, docs, guide and bundle text), DI6, DI7, DI8, DI9, DI10, with their tests
  - **_Boundary**: `packages/devkit-dist/src/`, `packages/devkit-dist/tests/`, `packages/devkit-dist/README.md`, `docs/development/reference/distribution.md`, `docs/development/reference/host.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `guides/INSTALL_GUIDE.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-07, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-dist_
  - _Exit-Check: just test-dist_
- [ ] [T-04] devkit-agt findings: R1, R2, R5, R7, R8, R9 (in-package), R10, A4, A5, A6, A7, A10, A11, H1, X2, with their tests
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/`, `packages/devkit/tests/unit/`, `packages/devkit/tests/integration/`, `packages/devkit/tests/e2e/features/`, `packages/devkit/README.md`, `docs/development/reference/worktree.md`
  - _Requirements: AC-01, AC-02, AC-07, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit_
- [ ] [T-05] scripts and devkit-adaptive findings: S1, S2, S4, S5, S6 (alias, recipe text, references), S7, S8, with their tests
  - **_Boundary**: `scripts/`, `justfile`, `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit-adaptive/src/`, `packages/devkit-adaptive/tests/`, `packages/devkit-adaptive/README.md`, `docs/development/reference/exec.md`, `docs/development/reference/adaptive.md`, `tools/devkit-dev/src/devkit_dev/bundle/instructions/testing.md`
  - _Requirements: AC-01, AC-02, AC-04, AC-05, AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-adaptive_
  - _Exit-Check: uv run pytest packages/devkit/tests/e2e/package/test_affected_tests.py -q_

## Wave 2
- [ ] [T-06] Cross-package names: A2 = SP19 and A9 (public worktree lifecycle and integration service helpers, all callers), D7 (devkit-spec copies), X4 (devkit-spec paging check through the devkit-docs helper)
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/worktree/`, `packages/devkit/src/devkit_agt/features/integration/`, `packages/devkit/tests/`, `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-01, AC-08, AC-09_
  - _Depends-On: T-01, T-02, T-04_
  - _Exit-Check: just test devkit-spec_
  - _Exit-Check: just test devkit worktree_
  - _Exit-Check: just test devkit integration_
- [ ] [T-07] Declare direct dependencies (X6 / S3) and refresh the lock
  - **_Boundary**: `packages/devkit-docs/pyproject.toml`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-adaptive/pyproject.toml`, `uv.lock`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv lock --check_

## Wave 3
- [ ] [T-08] One invocation constant (decision 6: X1 with DI9): `devkit_dist.base.invocation`, every importer, the `DEVKIT` copies and their equality tests removed; needs the `public_modules` entry of `.devkit/architecture.toml` removed (Host authority)
  - **_Boundary**: `packages/devkit-dist/src/`, `packages/devkit-dist/tests/`, `packages/devkit/src/`, `packages/devkit/tests/`, `packages/devkit-docs/src/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/src/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-06_
  - _Depends-On: T-06_
  - _Exit-Check: just test-affected --base 640cebe0e_

## Wave 4
- [ ] [T-09] Public names for D5 (browse helpers) and SP16 (entrypoints option validation in the use case); needs the matching `usecase_exceptions` entries of `.devkit/architecture.toml` edited (Host authority)
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-spec/src/devkit_spec/features/entrypoints/`, `packages/devkit-spec/tests/integration/features/entrypoints/`, `packages/devkit-spec/tests/unit/features/entrypoints/`
  - _Requirements: AC-09_
  - _Depends-On: T-08_
  - _Exit-Check: just test devkit-docs_
  - _Exit-Check: just test devkit-spec_

## Wave handoffs
