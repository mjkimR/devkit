---
name: spec-tasks
description: Decompose plan.md into verifiable tasks with their file scope (_Boundary:) and acceptance criteria (_Requirements:).
---

# spec-tasks: Task Breakdown Workflow

Rewrite the skeleton `tasks.md` beside `spec.md` and `plan.md` (stage `specify` of `sdd-spec-feature`, `plan-tasks`
of `sdd-spec-bugfix`), keeping its frontmatter. A bugfix bundle has none yet: create it with `id: TASKS-<slug>`,
`spec: SPEC-<slug>` and `plan: PLAN-<slug>`.

## Rules

- Each task yields one result that can be verified on its own; keep code and its tests in one task.
  Exception: if a behavior-preserving change lacks tests that pin the current behavior, write them in a task of their
  own, completed before the change.
- `_Boundary:` estimates the paths the task touches; use literal files or narrow directory prefixes, never globs.
  A Development worker may later add a recorded `(scope extension: <reason>)` entry to a `_Boundary:`. Name expected
  `docs/` paths initially. Use `(sync output)` boundary notes only on sequential lists. In a wave graph, record orchestrator-owned tracked sync outputs in the handoff.
- `_Requirements: AC-01, AC-02_` on a child line indented two spaces links the scenarios the task serves; a task
  covers every `[AC-NN]`.
- Follow each affected task’s `_Requirements:` IDs to `spec.md` §4, the original reading in `plan.md` §1 and the
  check in §6. Repair missing links before assigning the task or starting it yourself.
- Tasks hold implementation and verification only. Review, Living Spec sync and a bugfix's envelopes are stage
  evidence; the reproduction test is a task.
- Exception: if a task's tests carry `@pytest.mark.contract` markers naming a rule that exists only as a
  `target-docs.md` draft, write that draft into its owner document (capability or invariant) in the same task and name that document
  in its `_Boundary:`; otherwise each marker warns `DOCS_RULE_UNRESOLVED` until `spec-sync` and fails collection under
  `contract_strict`.
- Write no task counts; progress comes from the checkboxes.

```markdown
- [ ] **Task 1**: Domain types and validation, with unit tests
  - **_Boundary**: `src/app/domain/types.py`, `tests/domain/test_types.py`
  - _Requirements: AC-01_
  - **Verification**: `just test tests/domain/test_types.py`
```

## Opt-in waves

Keep an unmarked checklist for sequential work. To opt in, start consecutive column-zero `## Wave N` sections at 1 and assign every checkbox a unique spec-local `[T-NN]` ID with at least two digits. An active wave heading, task ID or graph-only field selects graph validation for the whole prefix.

```markdown
## Wave 1
- [ ] [T-01] Publish the shared interface
  - **_Boundary**: `src/interface.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: pytest tests/test_interface.py_
```

- Declare literal boundaries and direct-child requirements on every task. Give it exactly one `_Depends-On:` field with `none` or distinct IDs from earlier waves and one or more `_Exit-Check:` commands.
- Keep `.devkit/` out of every leaf `_Boundary:`. For an explicitly authorized manual registration, name the exact path, wave and orchestrator in `plan.md`.
- Write `_Exit-Check:` commands that read the working tree, because leaves do not commit before the wave commit: name `devkit rules check`, or `devkit rules check --staged` after staging, never `devkit rules check --ci`, which checks only committed changes.
- If a task edits a rule in a source bundle, name pytest on that rule's source `tests/` directory in its `_Exit-Check:` (`pytest <bundle root>/rules/<rule_folder>/tests`), not `devkit rules test RULE-<id>`: that command runs the `.devkit/managed` copy, which only the orchestrator's `devkit sync` refreshes. The orchestrator runs `devkit rules test RULE-<id>` after that sync.
- Split tasks as finely as disjoint literal boundaries allow.
- If a task knowingly breaks a test that a later task repairs, give it at most one optional `_Expected-Red:` field: one or more backticked test IDs, then `until T-NN` naming the clearing task in a strictly later wave (``_Expected-Red: `tests/test_reader.py::test_old_api` until T-02_``). The field counts only when present in `tasks.md` at the breaking wave's recorded starting HEAD, so add it before that wave starts.
- Order removals and moves add-migrate-remove by default (expand, migrate, contract) so lint, type and rule checks stay green at every wave boundary. If no order keeps repository rules passing, merge those waves.
- Keep a non-final wave's `_Exit-Check:` commands within the between-wave tier of the wave procedure (step 5). Put the project's complete verification on final-wave tasks. Give an acceptance criterion that only the final complete set proves to a final-wave task, the owner of the output it covers when that task is in the final wave, whose `_Exit-Check:` names that check.
- Put the shared interface or its boundary test in an earlier wave and name its task ID as a dependency of each consumer.
- Keep each retained `scope_extensions` scanner ordinal fixed during edits. Repair an earlier wave in its existing task boundary. If that cannot cover the repair, hold for Host replanning before editing. Append a later task only where its dependencies preserve order and frozen ordinals.
- Reserve the first column-zero `## Wave handoffs` for append-only attempts. Fence quoted checklists and headings there. Follow [the wave procedure](../spec-orchestrate/references/waves.md) to dispatch and release.
- Run `devkit spec wave check --unit <dir>`; repair any reported edge, scope or handoff error before dispatch.

## Completion

- [ ] `devkit rules check <dir>` reports no `RULE-task-coverage` violation, and `<!-- devkit:skeleton -->` is gone.
- [ ] `devkit workflow next --unit <dir>` shows the stage exit met.
