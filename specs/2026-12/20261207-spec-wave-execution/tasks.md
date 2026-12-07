---
id: TASKS-spec-wave-execution
spec: SPEC-spec-wave-execution
plan: PLAN-spec-wave-execution
---

# Task breakdown for `SPEC-spec-wave-execution`

Each boundary lists the source, tests and Living Spec paths owned by the task. Dispatch only the implementation and test paths to leaves. The orchestrator retains Living Spec reconciliation, shared tooling, generated outputs and Unit records. Run exit checks on the combined tree.

For the pilot, record baseline, fixture, host invocation capability, elapsed time, prior diffs reloaded and defects first found in whole-spec review for each matched pair. Exercise disjoint concurrent edits, overlap and reserved-path refusal, an active checklist after the handoff heading and its fenced counterpart, and colliding indirect outputs. Interrupt a writer, inject an outside-union change, fail a combined exit and resume after a context reset and prerequisite repair. Record attribution when available, the limit of union inspection otherwise, the actual-range independent code review at low effort and the separate reconciliation result. The orchestrator retains observations with the existing handoff and turn evidence.

## Wave 1

- [x] [T-01] Read task metadata and handoff entries with the shared Markdown scanner. Preserve legacy ordinals, ACs, multiline boundaries and extension annotations. Test active, fenced, commented and malformed tails, including a sequential prefix.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py`,
    `packages/devkit-spec/tests/unit/features/entrypoints/test_boundary_extensions.py`,
    `packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py`
  - _Requirements: AC-01, AC-03, AC-07_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/unit/features/entrypoints_

- [x] [T-02] Ship the optional implementer in the core preset. Test its inherited model and effort, read-only Git authority, named tools, sandbox settings and prompt in each of the three host projections.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/implementer.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`,
    `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
  - _Requirements: AC-08, AC-09, AC-10, AC-19_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py_

- [x] [T-03] Define the five wave advisories and implement static path admission. Exercise equal paths, ancestors, sibling prefixes, symlinked existing ancestors of new files, root equality, escapes and every reserved destination. Assert the first conflict and corrective action.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/base/errors.py`,
    `packages/devkit-spec/src/devkit_spec/features/worker/services/wave_paths.py`,
    `packages/devkit-spec/tests/unit/features/worker/test_wave_paths.py`
  - _Requirements: AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/unit/features/worker/test_wave_paths.py_


## Wave 2

- [x] [T-04] Mount wave check and validate task fields, IDs, dependencies and tail before path checks. Read the Unit before reconciliation. Test both formats, exact outputs, all failure exits, first failure order and relative paths from a subdirectory. Check the completed task graph of this Unit through the public command.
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

- [x] [T-05] Teach Planning, Development and direct Host callers to dispatch, verify and report one wave. Cover frozen ordinals, planning scouts and independent reviews, leaf briefs, fallback, indirect outputs, quiescence, attribution and final combined exits. Assert the independent code-review exception at low effort separately from reconciliation.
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

- [x] [T-06] Implement the recovery procedure and exercise it on first-parent fixture history. Verify all five handoff items, unique introductions under the shared scanner, unchanged entries, ancestry, intermediate changes and index/working-tree evidence. Reproduce a held higher wave after a lower repair, a fenced duplicate, rewritten evidence and both worker refusal codes.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`,
    `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`,
    `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`,
    `docs/operations/OPS-spec-wave-recovery.md`
  - _Requirements: AC-07, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-19_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py_


## Wave 3

- [x] [T-07] Run matched serial and wave pilots on the same eligible S/M/L inputs. Use a reproducible fixture with a shared prerequisite and two disjoint consumers. The orchestrator runs the live dispatch and recovery drills in the opening pilot protocol and records measured results in the green handoff.
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py`
  - _Requirements: AC-04, AC-06, AC-08, AC-09, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18, AC-20_
  - _Depends-On: T-04, T-05, T-06_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py_
  - _Exit-Check: just lint_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: .venv/bin/devkit sync --check_
  - _Exit-Check: .venv/bin/devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-01, T-02, T-03

1. T-01 changed the bundle reader and its boundary and wave reader tests. T-02 registered the implementer template and tested its host projections. T-03 added advisory classes, canonical path admission and its unit tests.
2. The Host reserved commits for the Phase B boundary and authorized combined-tree verification between waves. The three waves share this starting HEAD.
3. The combined entrypoints, role and path suites passed all 123 tests. HEAD and index matched the baseline. All nine changed paths matched the three assignments.
4. Commit-backed restart evidence is pending the Host commit.
5. Wave 2 may consume the task reader, implementer role and path admission API in this checkout under the Host's Phase B instructions.

### Wave 1 / attempt 2 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-02

1. T-02 added the required spec context preflight to the implementer template.
2. The broader steering-guidance suite exposed the omission after the role projection tests passed.
3. The entrypoints, role contracts, static paths and steering-guidance suites passed together (235 tests).
4. Host commit pending as in attempt 1.
5. Verify Wave 2 against this corrected role before starting the pilot.

### Wave 1 / attempt 3 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-01

1. T-01 refined the reader and boundary regression test for quoted graph paths containing commas or parentheses.
2. T-04 integration exposed the need to preserve the same literal destination in both consumers.
3. All 22 entrypoints tests and 46 CLI/graph tests passed, followed by 385 tests on the combined tree.
4. The checkout awaits its Host commit.
5. Wave 2 consumes this reader for static admission.

### Wave 2 / attempt 1 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-04, T-05, T-06

1. T-04 added the wave command, worker use case, graph admission, README and tests. T-05 updated dispatch, effort, review and worker guidance and its contract tests. T-06 added the restart procedure and Git history integration tests.
2. T-04 consumed the corrected Wave 1 reader. The Host scheduled Living Spec updates for Phase C.
3. Combined reader, path, CLI, roles, guidance and recovery suites passed all 385 tests. This Unit returned `[WAVE_CHECK: valid]` and `{"status":"valid"}`. The staged diff was empty.
4. The checkout awaits its Host commit.
5. Wave 3 can exercise the public CLI, host projection and recovery procedure on the combined tree.

### Wave 3 / attempt 1 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-07

1. T-07 added `packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py`. It exercises the same shared interface and two consumers against the existing proposal-scaffold, namespace-steering and partial-ADR Units whose recorded sizes are S, M and L.
2. An additional live Codex run dispatched two independent consumers to disjoint temporary outputs for each size. Rendezvous ensured both consumers were active at once. Codex invocation worked; the shared checkout supplied union evidence without independent writer attribution. Claude Code and Antigravity were checked through projections only.
3. The combined pilot/recovery suite passed all 11 tests. In the reproducible fixture the serial/wave times (ms) were S 0.604/0.833, M 0.596/0.800 and L 0.621/0.767, including combined verification. The separate live Codex serial/wave intervals (ms) were S 0.752/4661.037, M 0.634/25.511 and L 0.356/25.498; wave intervals include rendezvous and dispatch skew. Neither arm reloaded prior diffs. Independent low-effort whole-pilot code review reconstructed every artifact from source and found zero defects for each size. The orchestrator separately verified reconciliation by comparing the two intended reports and their contents for all three Units. SHA-256 of coverage, NUL, boundaries: S `47ebb4f8f64e7993a2c7d8b794e5a23fb11939da52eb259724906602a29dc670`, M `2790bb9f4a412429c90664cc6e654c2e23e5766716bd5c45af2965af99fb3f74`, L `cd4f728ff9451ebf7204fc538cab8b41d7bbb9535d7e2e243cc0e1efe5b69ad4`.
4. The refusal and recovery fixtures verified overlap, reserved and indirect outputs, active versus fenced handoff tails, interrupted writes, unexplained dirt, combined failure and first-parent restart. Measurements describe these three tasks on this host.
5. Host retains commit and envelope authority. The next activity reviews the complete working-tree change.

### Wave 1 / attempt 4 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-01, T-03

1. T-01 attached structural boundary errors to declaration lines in the bundle reader. T-03 reserved the backing paths of the named Unit records in wave_paths.py and added path regressions.
2. Independent review exposed a journal alias that passed static admission and a diagnostic that masked an earlier dependency error.
3. The journal alias reproduced before repair. Both graph ordering regressions failed before repair. The combined Wave 1 suites passed 128 tests after repair.
4. Later green evidence predating these repairs requires fresh verification.
5. Consume the repaired reader and reservation checks in Wave 2.

### Wave 2 / attempt 2 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-04, T-05, T-06

1. T-04 reports structural errors in source order. T-05 updated worker, orchestrator, delegation and task guidance and its regression test. The orchestrator ran sync; its tracked output was `.devkit/installation.json` (sync output). Managed and host projections were regenerated from the bundle sources.
2. Independent review found that admitting a tracked sync output as a leaf path would invalidate subsequent dispatch. The Host now verifies sync provenance before supplying the complete worker inspection scope.
3. The sync scenario failed before repair. A real synced fixture now passes dependent admission and explicit worker inspection while retaining reserved-path refusal. Wave 2 graph, CLI, dispatch, effort and history suites passed 152 tests.
4. The earlier Wave 3 evidence requires rechecking against these inputs.
5. Run the matched pilot and combined workspace checks.

### Wave 3 / attempt 2 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-07

1. T-07 repeated the matched fixture checks against the repaired reader, graph validator, path checks and dispatch procedure.
2. The independent review required upstream fixes. The pilot fixture and its inputs were unchanged.
3. All five matched pilot and failure-drill tests passed on the repaired inputs. The preceding Wave 2 checks included the first-parent history drills.
4. The Host retains the requested commit and formal review records.
5. Present the whole working tree and its final verification to a fresh independent reviewer.

### Wave 1 / attempt 5 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-03

1. T-03 updated wave_paths.py and test_wave_paths.py to preserve lexical reservations for unresolved optional records.
2. Round 2 found that a cyclic optional record prevented an unrelated declaration from passing.
3. Three real symlink regressions failed before repair. All 37 path tests and the 131 combined Wave 1 tests passed after repair.
4. The repaired input requires a repeat of downstream verification.
5. Verify Wave 2 with optional-record cycles confined to declarations that traverse them.

### Wave 2 / attempt 3 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-04, T-05, T-06

1. The Host can collect the exact tracked receipt from the preceding handoff: `.devkit/installation.json` (sync output).
2. Round 2 requested an explicit annotation on the tracked path before the Host records the journal.
3. All 152 combined graph, CLI, dispatch, effort and recovery tests passed with the Wave 1 repair.
4. The prior Wave 3 result predates the repaired inputs.
5. Repeat the Wave 3 pilot and workspace exits on this tree.

### Wave 3 / attempt 3 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-07

1. T-07 retested all matched fixture cases and failure drills on the final inputs.
2. The optional-record repair leaves the matched fixtures unchanged.
3. All five pilot tests passed after Wave 2 re-verification.
4. Host commit and formal envelopes remain pending.
5. Submit the combined tree to the next independent technical review.

### Wave 1 / attempt 6 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-03

1. T-03 changed wave_paths.py and its path tests to verify filesystem traversal before reserving a backing destination.
2. A broken link traversing a regular file followed by a parent component could otherwise reserve unrelated workspace paths.
3. Two real filesystem cases failed before repair. The 39 path cases and the 133 combined Wave 1 tests passed.
4. Host commit and formal records remain pending.
5. Verify the dependent CLI and worker procedures again.

### Wave 2 / attempt 4 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-04, T-05, T-06

1. The worker CLI and dispatch procedures were exercised on the corrected admission service.
2. Rechecked the dependent wave following the earlier path repair.
3. All 152 combined Wave 2 tests passed.
4. Host commit and formal records remain pending.
5. Repeat pilot verification on this input.

### Wave 3 / attempt 4 — green

Starting HEAD: 200f4c620263ad54322acdbdc3aec5107c05f979
Observed base: 200f4c620263ad54322acdbdc3aec5107c05f979
Task IDs: T-07

1. The pilot reran all three matched cases and both failure-drill tests.
2. Rechecked the final wave following the repaired prerequisite.
3. All five pilot tests passed.
4. Host commit and formal records remain pending.
5. Submit final verification and actual files for independent review.
