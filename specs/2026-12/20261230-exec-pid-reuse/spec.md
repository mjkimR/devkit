---
id: SPEC-exec-pid-reuse
title: Keep tracking orphans when process IDs are recycled
summary: "Prevent completed child groups and historical process IDs from interrupting long isolated runs. Continue tracking orphans and refuse unsafe signalling, terminal results and cleanup when ownership is uncertain."
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-HARN-isolated-execution]
related_usecases: [UC-execute-an-isolated-command]
workflow: sdd-spec-bugfix
---

# [SPEC-exec-pid-reuse] Keep tracking orphans when process IDs are recycled

## 1. Problem Statement & Motivation

**Purpose.** An agent waiting for a long isolated command needs its native result even if the OS recycles a completed child's PID. The supervisor still has to account for orphaned writers before cancellation or cleanup.

## 2. Defect Characterization

- **Current behavior**: A macOS E2E run reported "established group leader identity changed" before pytest passed. The observation covered 4,980 PIDs and 172 retained groups. The exact conflicting PID is unknown. In a controlled replay a completed secondary group survives in the ownership set. Later reuse aborts supervision. After poll, even a former nonleader can cause the same loss of terminal evidence.
- **Expected behavior and its basis**: Keep the full history while confirming current ownership under `CAP-HARN-isolated-execution` §§3–4 and `SPEC-async-e2e-verification` AC-12.
- **Behavior to preserve**: `test_processes.py`, `test_terminal_guards.py` and `test_supervisor_recovery.py` cover identity checks, orphan discovery, guarded cancellation, cleanup and fresh enumeration. They lack repeated gaps and reuse within one phase.
- **Reproduction conditions**: Run `uv run pytest -q packages/devkit-agt/tests/integration/features/isolated_execution/test_pid_reuse.py` on the committed tests before and after the fix. Simulate child 100, leader 200, two scans with group 200 gone and a later unrelated 200 in group 777. Vary identity, ancestry and timing around poll without depending on real PID wrap.

## 3. Non-Goals

1. **Scope Excluded**: Changing retained runs, CLI or record formats, isolation boundaries, platform support, or cancellation and cleanup policy.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recycled leader or ordinary PID
- **Given** a managed identity has ended and its former group, if led by it, is confirmed gone.
- **When** an unrelated process acquires that PID within one phase, including on a fresh post-poll scan.
- **Then** the agent gets the native result after managed shutdown. The supervisor retains the old identity and neither adopts nor signals the stranger (`CAP-HARN-isolated-execution` §3 rules 5, 7 and §4).

### [AC-02] New managed child
- **Given** the OS has recycled a managed PID.
- **When** a new process has a distinct birth and confirmed ancestry or established group membership.
- **Then** discovery tracks the new process independently and retains both identities. Cancellation targets only the current managed identity (`CAP-HARN-isolated-execution` §3 rule 5 and §4).

### [AC-03] Orphan survives enumeration gaps
- **Given** a secondary group still exists through multiple missing snapshots.
- **When** an orphan becomes visible after the direct child exits.
- **Then** the supervisor discovers it before publishing any result, confirms shutdown after fresh enumeration and includes the orphan in cancellation (`CAP-HARN-isolated-execution` §3 rules 5, 6 and 9).

### [AC-04] Ambiguous ownership
- **Given** an established leader has changed without retirement, was never identified after reap, or the OS denies a required check.
- **When** supervision or cancellation encounters that uncertainty.
- **Then** it leaves unknown ownership without a terminal result, signalling the stranger or permitting cleanup (`CAP-HARN-isolated-execution` §3 rules 4–7 and 9).
