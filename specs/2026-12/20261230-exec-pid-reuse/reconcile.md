---
reconcile_id: REC-exec-pid-reuse
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-isolated-execution.md
    resolution: modified
formal_docs:
  design: "none: The captured supervisor uses the existing process identity and state fields without changing their format."
  domain: "none: Birth and PID still identify a process and ownership still guards terminal outcomes."
  operations: "none: Unknown ownership retains evidence and refuses cleanup with the existing recovery instructions."
---

# [REC-exec-pid-reuse] Current ownership and process history

`CAP-HARN-isolated-execution` §3 rule 9 and §4 distinguish retained identities from current ownership. Multiple missing snapshots cannot prove a group's exit. A new managed child can reuse a retired PID without inheriting its authority. No planned rule or model changes apply.

In `packages/devkit-agt/src/devkit_agt/features/isolated_execution/repositories/runtime.py`, `_discover` separates the current PID map from retained observations and validates established leaders on both scans. The denial, cancellation, post-poll and delayed orphan cases in `test_pid_reuse.py`, including a replacement forming a new group, verify these conditions. `test_terminal_guards.py` checks that ambiguous leaders leave no terminal result. The command lifecycle E2E suite exercises cancellation and guarded cleanup.

Design stays local to that supervisor. It still records the same identity fields and positive quiescence proof. The domain meanings of a managed process and terminal result, and the recovery steps in the execution reference, stay the same. `UC-execute-an-isolated-command` extensions 4b, 3b and 5a retain their outcomes. The supervisor remains a repository helper behind the existing CLI and use case entrypoints under `ARCH-05-2-components` §3.
