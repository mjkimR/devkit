---
id: PLAN-agent-working-context
spec: SPEC-agent-working-context
---

# Technical Plan: `SPEC-agent-working-context` Recover each agent’s task notes after compaction

## 1. Constitution & Invariant Review

No conflict or new ADR. Apply the agreed manual decisions in `SPEC-agent-working-context` §5 throughout.

- AC-01. Read `ADR-task-approach` §4, `CAP-DIST-sync-and-transactions#unresolved-continuation`,
  `ADR-adaptive-kernel-recast` §4 and `global/intent/adaptive-delegation`, Priority. Keep the existing
  resolver and all note-free routes. No command chooses a task or maintains a ledger.
- AC-02. Read `global/intent/orchestration-purpose`, Priority. The Host needs the latest correction even
  when verification takes another exchange. A delegate sees only its assignment.
- AC-03. Read `CAP-DIST-context-and-playbooks` §2 and `CAP-DIST-sync-and-transactions#task-continuity`.
  `MAT-agent-working-context-evidence` shows no proven implicit assignment transport. Enable none.
- AC-04. Read `ADR-devkit-local-concurrency` §4, `global/intent/local-concurrency`, Priority and
  `CAP-DLV-adaptive-development#unfinished-work-kept`. Compare under lock instead of inferring ownership.
- AC-05. Read `INV-request-ownership` §2 and `ADR-adaptive-host-discretion` §4. Keep truthful stop and
  authorization checks in the handoff. A version proves neither.
- AC-06. Read `CAP-DLV-adaptive-development#current-context-record`,
  `CAP-DLV-adaptive-development#sequence-pointer` and `CAP-DLV-adaptive-development#host-scratchpad`.
  The Host can delegate the single current-context update. No sequence notes enter this store.

## 2. Architecture Overview & Impact

US-1 through US-3 use one common distribution project feature. The Development bundle owns the decision
to save, the interruption checks and a standalone handoff for each approach. No new feature edge.
The handoff still applies at c91122e8. The command map and installed plugin inventory have no `context`.
Reserve it and document the third-party entry point rename. Keep the harness optional.

Reuse the following contracts. Paths below the project feature start at
`packages/devkit-dist/src/devkit_dist/features/project/`.

- T-01 uses `libs/devkit-core/src/devkit_core/core/git.py#run_git_text` for absolute Git paths,
  `libs/devkit-core/src/devkit_core/core/locks.py#file_lock` for bounded process exclusion and
  `libs/devkit-core/src/devkit_core/core/files.py#atomic_write_text` with mode 0600 for replacement.
- T-01 and T-02 use `models/strict_json.py#strict_json_loads` on decoded UTF-8 with constants rejected.
  T-02 uses `usecases/task_approach.py#ResolveTaskApproach` only for continuations.
- T-03 uses `packages/devkit-dist/src/devkit_dist/adapters/cli.py#sentinel` and its exported
  `libs/devkit-cli/src/devkit_cli/output.py#echo_json` and project workspace resolution.
- Separate private file checks from installation receipts, whose schema and ownership differ.
  Leave assignment-specific helpers unmarked because only this command consumes them.

Reflect `PROP-agent-working-context-target` at all nine targets. CAP-DIST-working-context owns behavior,
`CAP-HARN-agent-guidance` owns recovery instructions and `UC-route-development-intent` owns the returning
actor's goal. Update `ARCH-05-1-containers`, `ARCH-05-2-components` and `ARCH-05-3-command-plugins`
for project responsibility and registration. The distribution reference owns syntax and error remedies.
Compare the final command with DESIGN-working-context's file datasheet and
`DOMAIN-delivery-relationships`' example with a Host and two children after replacement.
No operations page. Each refusal has a direct advisory and the existing approach owns verification.

## 3. Component & Interface Design

```text
context (lazy Click group) -> WorkingContext -> ResolveTaskApproach
                                           -> ContextStore -> common Git directory
```

The following interface settles the seams before parallel work. In `usecases/working_context.py`,
`WorkingContext(BaseUseCase).execute(root: Path, operation: str, raw: bytes, *, confirm: bool = False,
evidence: bool = False, replace: bool = False, preview: bool = False) -> dict[str, object]`.
Read the actual thread from CODEX_THREAD_ID. In `repositories/working_context.py`,
`ContextStore(root: Path, project: str, task_id: str, assignment: str)` verifies the canonical Git
toplevel and common directory against root and project. It exposes `read() -> dict[str, object] | None`,
`locked(*, create: bool = False)` as a context manager, `write(record: dict[str, object]) -> None`
and `remove() -> None`. The use case validates the complete schema of every read before returning or
mutating it. Storage owns ContextUnavailableError, including storage decoding and shape errors.
The models module owns ContextUnverifiedError and ContextStaleError. Each accepts a safe message.

Normative stdin and output for `devkit context`, in addition to the blueprint. One flat UTF-8 JSON
object, no extra fields, no blank strings. All fields strings unless specified. Keys common to
all explicit operations are `task_context` (active continuation object), `project` (canonical
absolute common Git directory), `worktree` (canonical absolute invocation checkout root),
`request` (stable reference) and `assignment` (stable key). Run in the bound worktree.
Treat declarations as independent handoff attestations within one user's permissions.
No shell variable authenticates the Host.

- Host operations add `host` (current observed Host thread) and `authorized: true`.
  Bind adds `caller` (assigned thread), `role` (host, writer or reader), `scope`, `name`,
  `completion`, `brief`. Only host uses assignment host, bound to the Host thread.
  Other roles need a distinct caller. Return assignment, generation and revision.
- Refresh --confirm and checkpoint add `caller`, `role`, `scope`, `confirmed: true`.
  Match the exact stored task, request, project, worktree, assignment and caller, including observed
  thread. Bare refresh reads no stdin and refuses. Refresh returns assignment, name, role, scope,
  completion, brief, generation, revision and current progress fields. Only --evidence reveals evidence.
- Checkpoint also requires `generation`, `revision` (integer) and `changes` (nonempty object).
  Permit progress, pending, next_action, instruction, rationale and evidence (array of links).
  Require instruction, rationale and next_action together for a correction. Keep a Host-only
  outstanding field for assignment summaries. No reader writes. Return generation and revision.
- Bind --replace and retire add `previous_caller` and `stopped: true` to common and Host fields.
  Preview needs nothing else and returns just generation and revision. Both apply forms require that
  pair. Replacement adds the bind fields, rotates the generation and keeps progress only within
  unchanged role and scope. Otherwise start from the newly approved brief. Retire returns
  `retired: true`. Return one object for --format json or escaped sentinels for text.

## 4. Storage & State Management

Under the private (0700) common Git `devkit-context/` use one safe digest of project, task ID and
assignment for each private JSON file and sibling lock. Verify the entire stored task, including origin.
Store version 1, binding, progress fields, fresh UUID generation and nonnegative revision starting at zero.
Reread, validate, compare and replace or remove under that slot's lock. Only a fresh bind creates storage.
Read and preview need no lock file. Reject unsafe links, permissions, malformed or unsupported records.
The store is disposable and does not defend against an adversarial process under the same user.

## 5. Error Handling & Edge Cases

Exit 0 on success. Exit 2 with CONTEXT_UNVERIFIED for missing or ambiguous identity, CONTEXT_STALE
for obsolete mutations and CONTEXT_UNAVAILABLE for inaccessible or corrupt storage. Keep the existing
argument, continuation, unsafe-path and lock advisories. No private values in errors or candidate lists.
Honor `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol`.

## 6. Verification & Test Plan

- AC-01. Compare active evidence before and after opt-out, default changes and repeated loads.
- AC-02. Compare Host, writer and reader next steps after a correction and loss of the receipt.
- AC-03. Check text and JSON from real processes for withheld fields on ambiguity, conflict and corruption.
- AC-04. Race writers, fault replacement and retry. Check exact versions and rejection after reuse.
- AC-05. Preview both actions after interrupted work. Check stale rejection, stopped actor and uncertain effects.
- AC-06. Compare the handoff in a checkout without notes. Check the sequence exception and all four triggers.

Use the exact exits in `TASKS-agent-working-context` on the same source, adding fresh disposable pytest
basetemps. The Host owns live baseline and compaction comparison. Report simulated cases separately.
No hooks, paid sessions or implicit route. Rerun affected checks after edits.
