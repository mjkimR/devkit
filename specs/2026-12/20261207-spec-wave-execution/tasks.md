---
id: TASKS-spec-wave-execution
spec: SPEC-spec-wave-execution
plan: PLAN-spec-wave-execution
---

# Task breakdown for `SPEC-spec-wave-execution`

Each boundary lists the source, tests and Living Spec paths owned by the task. Dispatch only the implementation and test paths to leaves. The orchestrator retains Living Spec reconciliation, shared tooling, generated outputs and Unit records. Run exit checks on the combined tree.

For the pilot, record baseline, fixture, host invocation capability, elapsed time, prior diffs reloaded and defects first found in whole-spec review for each matched pair. Exercise disjoint concurrent edits, overlap and reserved-path refusal, an active checklist after the handoff heading and its fenced counterpart, and colliding indirect outputs. Interrupt a writer, inject an outside-union change, fail a combined exit and resume after a context reset and prerequisite repair. Record attribution when available, the limit of union inspection otherwise, the actual-range independent code review at low effort and the separate reconciliation result. The orchestrator retains observations with the existing handoff and turn evidence.

## Wave 1

- [ ] [T-01] Read task metadata and handoff entries with the shared Markdown scanner. Preserve legacy ordinals, ACs, multiline boundaries and extension annotations. Test active, fenced, commented and malformed tails, including a sequential prefix.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py`,
    `packages/devkit-spec/tests/unit/features/entrypoints/test_boundary_extensions.py`,
    `packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py`
  - _Requirements: AC-01, AC-03, AC-07_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/unit/features/entrypoints_

- [ ] [T-02] Ship the optional implementer in the core preset. Test its inherited model and effort, read-only Git authority, named tools, sandbox settings and prompt in each of the three host projections.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/implementer.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`,
    `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
  - _Requirements: AC-08, AC-09, AC-10, AC-19_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py_

- [ ] [T-03] Define the five wave advisories and implement static path admission. Exercise equal paths, ancestors, sibling prefixes, symlinked existing ancestors of new files, root equality, escapes and every reserved destination. Assert the first conflict and corrective action.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/base/errors.py`,
    `packages/devkit-spec/src/devkit_spec/features/worker/services/wave_paths.py`,
    `packages/devkit-spec/tests/unit/features/worker/test_wave_paths.py`
  - _Requirements: AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/unit/features/worker/test_wave_paths.py_


## Wave 2

- [ ] [T-04] Mount wave check and validate task fields, IDs, dependencies and tail before path checks. Read the Unit before reconciliation. Test both formats, exact outputs, all failure exits, first failure order and relative paths from a subdirectory. Check the completed task graph of this Unit through the public command.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/cli.py`,
    `packages/devkit-spec/src/devkit_spec/features/worker/cli/wave.py`,
    `packages/devkit-spec/src/devkit_spec/features/worker/usecases/check_wave.py`,
    `packages/devkit-spec/src/devkit_spec/features/worker/services/wave_graph.py`,
    `packages/devkit-spec/tests/unit/features/worker/test_wave_graph.py`,
    `packages/devkit-spec/tests/integration/features/worker/test_wave_check.py`,
    `packages/devkit-spec/README.md`,
    `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`,
    `docs/capabilities/harness/CAP-HARN-command-mount.md`,
    `docs/architecture/ARCH-05-2-components.md`,
    `docs/domain/delivery/DOMAIN-delivery-relationships.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-19_
  - _Depends-On: T-01, T-03_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/unit/features/worker/test_wave_graph.py packages/devkit-spec/tests/integration/features/worker/test_wave_check.py_
  - _Exit-Check: .venv/bin/devkit spec wave check --unit specs/2026-12/20261207-spec-wave-execution_

- [ ] [T-05] Teach Planning, Development and direct Host callers to dispatch, verify and report one wave. Cover frozen ordinals, planning scouts and independent reviews, leaf briefs, fallback, indirect outputs, quiescence, attribution and final combined exits. Assert the independent code-review exception at low effort separately from reconciliation.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/hosts.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`,
    `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`,
    `docs/architecture/ARCH-04-delivery-strategy.md`,
    `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`,
    `docs/architecture/ARCH-04-2-delivery-policy.md`,
    `docs/usecases/delivery/UC-drive-development-to-integration.md`
  - _Requirements: AC-02, AC-07, AC-08, AC-10, AC-11, AC-12, AC-13, AC-14, AC-18, AC-19_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py_

- [ ] [T-06] Implement the recovery procedure and exercise it on first-parent fixture history. Verify all five handoff items, unique introductions under the shared scanner, unchanged entries, ancestry, intermediate changes and index/working-tree evidence. Reproduce a held higher wave after a lower repair, a fenced duplicate, rewritten evidence and both worker refusal codes.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`,
    `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`,
    `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`,
    `docs/operations/OPS-spec-wave-recovery.md`
  - _Requirements: AC-07, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-19_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py_


## Wave 3

- [ ] [T-07] Run matched serial and wave pilots on the same eligible S/M/L inputs. Use a reproducible fixture with a shared prerequisite and two disjoint consumers. The orchestrator runs the live dispatch and recovery drills in the opening pilot protocol and records measured results in the green handoff.
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py`
  - _Requirements: AC-04, AC-06, AC-08, AC-09, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18, AC-20_
  - _Depends-On: T-04, T-05, T-06_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py_
  - _Exit-Check: just lint_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: .venv/bin/devkit sync --check_
  - _Exit-Check: .venv/bin/devkit rules check_
