---
id: PROP-task-approach-policy
title: Resolve one development approach per task
summary: "Keep the shared development approach as the default and let a new task choose explicitly. Give agents and commands the same answer across delegation, concurrent work and resumption."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/distribution/
priority: high
size: L
planning_effort: high
dev_effort: high
milestone: MS-adaptive-development-overhaul
boundaries:
  owns:
    - packages/devkit-dist/
    - docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    - docs/development/reference/distribution.md
    - docs/steering/glossary.md
  excludes:
    - packages/devkit-spec/
    - packages/devkit-adaptive/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-task-approach-policy] Resolve one development approach per task

## 1. Background & Hypothesis

A team wants to start an adaptive experiment while another contributor continues an SDD change in the same
repository. The shared setting chooses one approach, defaults to `sdd` and rejects local overrides
(`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md:669-686`). Changing that setting for a
single task would also change what other new requests inherit.

Keep the configuration contract and resolve the approach for each task separately. A task here means the
user's whole request through completion, including its follow-ups and delegated work. A common answer from
devkit-dist lets each workflow enforce its own obligations without requiring the other package.

## 2. Technical Spike Questions

- What minimal evidence identifies a task across CLI invocations, fresh sessions and separate worktrees?
  Compare explicit context propagation with reuse of existing task evidence. Include work without an SDD Unit.
- How can an upgraded checkout recognize ongoing work that predates task selection? Try concurrent tasks,
  stale context from finished work and a resume after a valid project default change.
- How should callers inspect both values and their sources while preserving existing consumers of
  `devkit config show` and committed configuration snapshots?

## 3. Proposed Design & Impact

| Input | Shared resolution |
| --- | --- |
| New ordinary request | Use the validated project default, including `sdd` when unset. |
| New request via `/spec` or `/adaptive-dev` | Select the requested approach only for this task. |
| Continuation, delegation or resume | Keep the original choice, including a choice inherited at intake. |
| Conflicting selection or unresolved resume | Explain how to identify the task or start separate work before any dependent write. |
| Next unrelated request | Resolve afresh independently of prior and concurrent choices. |

Expose the effective approach and its origin separately from project configuration. Leave storage and
transport to Planning. Preserve configuration validation, independent checks and retained-base protections.
A choice grants no extra permissions. Keep package availability, workflow entry, approvals and completion
with their respective consumers. Exclude automatic routing by request size, mixed lifecycles and new task
history requirements.

## 4. Lifecycle & Retirement Criteria

Demonstrate the matrix with unset, explicit SDD and explicit adaptive defaults in a dist-only installation.
Interleave opposite choices, resume each through a new caller and verify an unrelated request still inherits
the default. Exercise invalid configuration, conflicting evidence and an unidentifiable continuation without
writes. Check unchanged shared and local configuration bytes and compatible project inspection output.
Retire the draft through the normal proposal handoff or rejection process.
