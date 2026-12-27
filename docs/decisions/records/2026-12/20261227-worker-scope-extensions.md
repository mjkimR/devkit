---
id: ADR-worker-scope-extensions
title: "Record adjacent files and derived references in worker scope"
summary: "For Development workers, we allow recorded extensions for exact adjacent files and derived references to avoid interrupting an approved task, accepting review of necessity and possible merge conflicts."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-recorded-adjacent-path-extensions-for-development-workers
  - ADR-derived-reference-documents-as-worker-scope-extensions
supersedes: [ADR-orchestration-workers]
---

# [ADR-worker-scope-extensions] Record adjacent files and derived references in worker scope

## 1. Context & Problem Statement

An approved task can require a file outside its estimated scope. The existing adjacent classes cover files in
the same documented feature root or test mirror and existing Living Spec documents with the restated contract
ID. Derived references can also need edits. Stopping for every omission interrupts the task. Allowing arbitrary
additions would defeat the protection of the original boundary.

## 2. Decision Drivers

- Complete the approved task without routine operator intervention for an adjacent file.
- Keep protected and explicitly denied paths outside self-admission.
- Make local and cloud worker/reviewer obligations identical.
- Preserve optional inspection and existing CLI/envelope compatibility.
- Avoid a generic ownership-policy engine for a semantic review decision.

- Keep derived references in step within the unit that changes the behavior they restate.
- Give workers and reviewers one class to judge, with no contract ID required where none exists.
- Keep agent instruction files, agent assets and protected classes outside self-admission.

## 3. Considered Options

### Recorded adjacent-path extensions for development workers (ADR-recorded-adjacent-path-extensions-for-development-workers)

1. Keep strict scope and ask the Host for every extra path: simple, but retains the interrupted work this addresses.
2. Derive adjacency through a new ownership registry and configurable deny patterns: mechanical, with recurring
   configuration and layering cost beyond the adjacent-file failure.
3. (selected) Record adjacent exact-file extensions and review necessity and ownership: bounded autonomy with a typed audit.
4. Permit any repository file needed by the worker: small, but admits unrelated feature and configuration work.

### Derived reference documents as worker scope extensions (ADR-derived-reference-documents-as-worker-scope-extensions)

1. Keep the current classes: the Host keeps repairing missed references, and judgment stays inconsistent.
2. Require planners to name every derived reference up front: predicting them is the estimate that already misses.
3. (selected) Admit an exact existing derived reference document as a recorded Tier B class: bounded autonomy with the
   existing annotation, record and review.
4. Admit any documentation file: includes agent instructions and release documents that need Host authority.

## 4. Decision Outcome

### Admission and review

- The recorded extension is selected for bounded task continuity and proportionate verification.
  (ADR-recorded-adjacent-path-extensions-for-development-workers)
- Development workers admit an exact adjacent file only for an existing task and AC, with a task annotation and
  matching typed worker extension record. Initial declared scope remains distinct from extension admission.
  (ADR-recorded-adjacent-path-extensions-for-development-workers) → `CAP-DLV-delivery-roles` worker write
  boundaries
- Explicit payload denies prevail; protected classes and unrelated features require Host authority before
  writing. Test weakening, independent Git/sandbox restrictions and publication authority remain unchanged.
  (ADR-recorded-adjacent-path-extensions-for-development-workers) → `CAP-DLV-delivery-roles` worker write
  boundaries
- Optional `scope_extensions` records carry path, task, reason and requirements; old envelopes remain valid.
  (ADR-recorded-adjacent-path-extensions-for-development-workers) → `CAP-DLV-workflow-envelopes` worker fields
- Inspection preserves its existing scope list and full-replacement flags and adds structural extension
  evidence. Semantic adjacency and custom protected paths are reviewed rather than advertised as automatic
  enforcement. (ADR-recorded-adjacent-path-extensions-for-development-workers) → `CAP-DLV-delivery-roles` worker
  inspection
- A new task annotation and its reason are committed with the first source write. The typed list belongs to the
  single final or emergency worker envelope at turn end. Review checks annotation, task and AC before that
  record exists; Host validation and inspection subsequently enforce agreement. Rejected ranges retain existing
  recovery instead of discarding commits. (ADR-recorded-adjacent-path-extensions-for-development-workers) →
  `CAP-DLV-delivery-roles` worker result validation

### Derived references

- The recorded extension is selected because it keeps references in step and gives reviewers one rule, while the
  protected classes stay out. (ADR-derived-reference-documents-as-worker-scope-extensions)
- A Development worker may record as a Tier B extension an exact existing quick-reference document, user guide
  or the README of a package or tool that owns a source the unit changes, when its edited passages restate a
  public name, command or behavior the task changes.
  (ADR-derived-reference-documents-as-worker-scope-extensions) → `CAP-DLV-delivery-roles` worker write
  boundaries
- The extension's reason names the changed symbol, command or contract ID; the edit adds no document or section
  and changes only the restating passages. (ADR-derived-reference-documents-as-worker-scope-extensions) →
  `CAP-DLV-delivery-roles` worker write boundaries
- Agent instruction files, bundle and agent assets and release documents stay outside Tier B.
  (ADR-derived-reference-documents-as-worker-scope-extensions) → `CAP-DLV-delivery-roles` worker write
  boundaries
- The annotation, typed record, review severity, Tier C and inspection decisions are unchanged.
  (ADR-derived-reference-documents-as-worker-scope-extensions)

Supersedes in part `ADR-orchestration-workers`: rejection of unlisted paths that satisfy recorded Tier B admission only. Remaining range, sync-output, worktree, Git and host-permission decisions remain in force.

## 5. Consequences

Routine adjacent-file misses can finish with a reviewable record. The generic workflow envelope gains an additive
field used by the SDD consumer. Reviewers still judge ownership and necessity, and a derived scope pass alone
cannot prove that a mutable task boundary was authorized. No sealed journal, project ownership registry or
configuration setting is added. Optional inspection in a cloud orchestrator remains that orchestrator's choice;
this decision promises only the shared shipped worker/reviewer contract.

Units land with references in step, and parallel units that both extend into one reference document may conflict at
merge, which the conflict-tolerant integration absorbs. Reviewers judge whether each edited passage restates the
changed behavior. Inspection checks only structural evidence; agent instruction files remain a recognizable
protected class. If extensions into references start carrying unrelated cleanup, narrow the class.

## 6. Confirmation

Check scope records and admission in the following tests. Review only for necessity, protected paths and the
accuracy of each restatement.

- `packages/devkit-agt/tests/integration/features/workflow/test_envelope_scope_extensions.py`
- `packages/devkit-development/tests/integration/features/worker/test_scope_extensions.py`
- `packages/devkit-development/tests/integration/bundles/spec/test_scope_extension_guidance.py`
