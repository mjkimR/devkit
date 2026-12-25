---
id: CAP-DLV-spec-bundles
title: Spec Bundles
summary: "Spec creation scaffolds a bound Unit. Its task file supports sequential execution or an opt-in wave graph with validated dependencies, disjoint paths and an append-only handoff journal."
area: delivery
status: active
created_at: 2026-10-13
usecases:
  - UC-route-development-intent
  - UC-plan-and-hand-off-a-proposal
  - UC-drive-development-to-integration
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/specs.py
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/specs.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/specs.py
  - packages/devkit-development/src/devkit_spec/features/worker/cli/wave.py
---

# [CAP-DLV-spec-bundles] Spec Bundles

## 1. Summary

A spec bundle is the work unit of `spec`-depth work and of every handed-off proposal: a directory
`specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` whose `spec.md` is the anchor of a devkit workflow unit. `devkit spec new`
creates one without a proposal, writing the document IDs the spec rules expect (`devkit workflow new` would write an
`id` the rules reject) and binding `spec.md` to a delivery workflow. The same skeleton writer serves
`devkit spec proposal handoff` (`CAP-DLV-proposal-handoff`), which fills it from the proposal body.

## 2. Scope & Boundary

- **In-Scope**: `devkit spec new` (`create_spec`), the bundle layout and directory naming, the `spec.md`, `plan.md`
  and `tasks.md` skeletons and their skeleton marker, the workflow binding of `spec.md` and the `sdd-spec-bugfix`
  variant, the open spec units devkit-development's active-work provider reports (`CAP-DLV-spec-bundles#active-spec-units`),
  and the task format and static wave check.
- **Out-of-Scope**:
  - Proposal Planning: `CAP-DLV-proposal-planning`; handoff operations: `CAP-DLV-proposal-handoff`.
  - The stages that fill the skeletons, wave dispatch, combined verification and recovery: `CAP-DLV-delivery-workflows`.
  - Format, lifecycle, task coverage and reconcile rules over bundle files: `CAP-GOV-spec-rules`.
  - Namespace registration and resolution: `CAP-DOCS-namespaces`.
- **Non-Goals**:
  - **Scope Excluded**: filling a bundle's content. The skeletons carry placeholders; `spec-specify`, `spec-plan`
    and `spec-tasks` write the real content and remove the marker.
  - **Scope Excluded**: binding to a workflow that does not resolve. An explicit `--workflow` that does not resolve
    or validate is refused; only a default workflow without task context can fall back to an unbound bundle.

The skeleton, branch checks and workflow options below apply to formal SDD creation.
Only a valid explicit Adaptive anchor selects lightweight handling (`CAP-DOCS-document-model`).
Reserve slugs and translated aliases across namespaces and history for both paths,
except the source replaced in a verified change.

## 3. Business Rules & Policies

1. **Validate before writing**: `devkit spec new` MUST check the slug, `--namespace`, `--summary`, slug availability,
   `--task-kind` and an explicit `--workflow` before it writes anything; any refusal leaves the workspace unchanged.
2. **Slug normalization**: a leading `SPEC-` is dropped, then the proposal normalization applies (a leading `PROP-`
   and trailing `.md` dropped, every run of characters other than letters, digits, `_` and `-` becomes `-`, outer
   dashes trimmed, lower-cased). A slug with no letter or digit left, or longer than 59 characters (its activity
   branches `plan-<slug>` and `dev-<slug>` must fit devkit worktree's 64), is `SPEC_SLUG_INVALID`.
3. **One slug, one unit**: the command MUST refuse (`SPEC_EXISTS`) a slug whose `SPEC-<slug>` or `PROP-<slug>` any
   document declares as its ID or in its `aliases` (an alias declaration counts,
   `CAP-DOCS-document-model#declaration-across-contracts`), a proposal bundle `docs/work/proposals/PROP-<slug>/` or file
   `docs/work/proposals/PROP-<slug>.md`, and an existing bundle directory; `[TARGET]` lists them.
4. **Skeleton marker**: every file written carries `<!-- devkit:skeleton -->` as its first body line, right after
   the frontmatter. devkit's `not-skeleton(<file>)` check keeps `specify` (or `plan-tasks`) open until the file is
   written for real and the line removed. A skeleton-marked `spec.md` is exempt from `RULE-document-summary` until it
   is written.
5. **Binding**: For formal creation, `spec.md` is bound with devkit's `write_binding` (`workflow`) to `sdd-spec-<task-kind>` for
   `--task-kind feature|bugfix`, or to an explicit `--workflow`, default `sdd-spec-feature`. `--task-kind feature`
   binds like no option. Both options together, or a `--task-kind` outside `feature` and `bugfix`, is
   `ARGUMENT_INVALID` (`[TARGET] --task-kind`). The bound workflow is the only record of the work's `task-kind`: `spec.md` has no
   `kind` field. An explicit workflow that does not resolve or validate, or that names by path a
   definition other than the one discovered for its id (devkit's `WORKFLOW_NOT_BINDABLE`: the binding records only
   the id, so later lookups would find another definition or none), is `SPEC_WORKFLOW_INVALID` before writing.
   With task context the default must also validate or return the same error.
   Without task context an unavailable default leaves `spec.md` unbound with a `SPEC_UNBOUND` notice, whose
   `[FIX]` is `devkit workflow bind --unit <dir> --workflow <id>`.
6. **Bugfix bundles start with `spec.md` only**: a bundle bound to `sdd-spec-bugfix` gets no `plan.md` or
   `tasks.md`: the workflow writes them in
   `plan-tasks`, and skeletons would have to match the characterized criteria at the `characterize` stage's
   `lint-clean` exit (`RULE-task-coverage` skips a spec without `tasks.md`). Rationale:
   `ADR-delivery-classification`.
7. **Optional fields**: `summary` is written to `spec.md` only when `--summary` is given; without it the agent adds
   the field when removing the marker. `namespace` is written when `--namespace` is given, else when the current
   directory lies in a registered namespace (the current-directory default selection of `CAP-DOCS-namespaces`, without
   the every-namespace fallback); otherwise no field is written and the bundle is global. Direct specs have no milestone
   membership. The CLI has no `--milestone`/`-m` option and the creation API has no milestone parameter; unknown CLI
   options use the ordinary parser rejection. Optional unit `depends_on` is authored in frontmatter, without a creation
   flag.
8. **Roll back on failure**: any failure while writing, an interrupt included, removes what was written. An interrupt then
   propagates unchanged. An advisory error (such as
   `FRONTMATTER_INVALID` binding `spec.md`) is reported with its own code, any other failure as `SPEC_WRITE_FAILED`.
   A roll-back that could not remove something is always `SPEC_WRITE_FAILED`, whose message says the roll-back was
   incomplete and whose `[DETAIL]` lists what is left.
9. **On the slug's Development branch**: in a Git checkout, linked or base, the command MUST refuse
   (`SPEC_WRONG_BRANCH`) to run on another branch than `dev-<slug>`, before writing: a spec unit is Development's and
   lives on its activity branch, which inline Planning starts first (`devkit worktree start dev-<slug>`, with
   `--no-worktree` to stay in the current checkout). A workspace outside Git is not checked.
10. **Active spec units**: WHEN a formal spec unit's `spec.md` status read at a source of devkit-development's active-work provider
    (`CAP-DLV-proposal-planning#active-work-sources`) is other than `completed`, the provider MUST report it with the
    files of its `reconcile.md` `targets` as `via=reconcile`, or, while it has no `reconcile.md` with `targets`, those
    of its `target-docs.md` as `via=targets`, a `waived` target excluded. Exclude Adaptive workspaces from this inference. Shared lookup lists active and paused work independently of target mappings.

11. **Validate opt-in wave graphs**: WHEN the task section contains an active wave heading, a task ID in a checkbox title or a graph-only field, `devkit spec wave check` MUST validate the entire graph before dispatch. See `packages/devkit-development/tests/unit/features/worker/test_wave_graph.py`.
12. **Preserve sequential tasks**: IF the task section has no graph marker, THEN the reader MUST preserve checklist order, scanner ordinals, boundaries, extensions and AC interpretation. See `packages/devkit-development/tests/unit/features/entrypoints/test_boundary_extensions.py`.
13. **Validate the handoff section**: WHEN the shared Markdown scanner reaches the first active column-zero `## Wave handoffs`, the graph and boundary readers MUST end task metadata there and the wave check MUST validate the tail in either execution mode (§4.6). See `packages/devkit-development/tests/unit/features/entrypoints/test_wave_reader.py`.
14. **Retain scope-extension identity**: WHEN a task has retained ordinal-based `scope_extensions` evidence, replanning MUST preserve that task's scanner ordinal. See `packages/devkit-development/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`.

## 4. Interfaces & Data Contracts

`spec new` also registers the created bundle in the work-scope registry when invoked in a linked worktree.
The JSON result includes `scope` (or `null`) and primary creation notices; text includes a
`SCOPE` sentinel on successful registration. Registration is best effort and leaves the created bundle intact
(`CAP-COLL-work-scope-registry` §4.6). The pure `create_spec` operation
continues to create and bind only; delivery owns the composed operation.

### 4.1 Command

```text
devkit spec new <slug> [--title/-t TEXT] [--summary TEXT] [--task-kind feature|bugfix | --workflow <id>] [--namespace <name>]
                       [--date YYYY-MM-DD] [--task-context JSON] [-w/--workspace-root DIR] [--format text|json] [-q] [-v] [--strict]
```

| Option | Meaning |
| --- | --- |
| `--task-context JSON` | Optional continuation for identified SDD work. See Approach precondition. |
| `--title/-t` | Spec title (default: the slug). |
| `--summary` | Write `summary: <text>` into `spec.md`: one or two English sentences saying what the spec defines. After stripping surrounding whitespace, empty, longer than 300 characters, or containing a letter outside the Latin script: `ARGUMENT_INVALID` (`[TARGET] --summary`), nothing written. |
| `--task-kind` | Task kind of the work: `feature` (default) or `bugfix`; `spec.md` is bound to `sdd-spec-<task-kind>` (`bugfix` writes `spec.md` only). Excludes `--workflow`. |
| `--workflow` | Explicit workflow ID `spec.md` is bound to (default `sdd-spec-feature`; `sdd-spec-bugfix` writes `spec.md` only). Excludes `--task-kind`. |
| `--namespace` | Write `namespace: <name>`: `global` or a namespace registered in `[[tool.docs.namespaces]]`, else `ARGUMENT_INVALID` with the valid names in `[FIX]`. Omitted: the namespace of the current directory, if any (`CAP-DLV-spec-bundles#optional-fields`). |
| `--date` | Bundle date (default: today): the directory name and `created`. |

```bash
uv run devkit spec new login-flow --title "Login flow"              # sdd-spec-feature
uv run devkit spec new crash-on-save --task-kind bugfix             # sdd-spec-bugfix: spec.md only
uv run devkit spec new login-flow --summary "Defines how users sign in with email and password."
```

Text output, then `[NEXT_CMD: ...]` only when `spec.md` is bound:

```text
[SPEC: SPEC-login-flow path=specs/2026-10/20261013-login-flow workflow=sdd-spec-feature]
[NEXT_CMD: uv run devkit workflow next --unit specs/2026-10/20261013-login-flow]
```

`workflow=-` means unbound. The `[SPEC: ...]` line ends with `namespace=<name>` when the bundle reports a namespace:
the field written, else `global` in a workspace that registers namespaces; a global bundle in a workspace without
registered namespaces reports none (no field). JSON: `id`, `dir`, `workflow`, `namespace` (the same value, `null` when
none is reported), `next_command`, `notices`.

### 4.2 Bundle Layout

```text
specs/<YYYY-MM>/<YYYYMMDD>-<slug>/
├── spec.md          # SPEC-<slug>: the anchor; requirements, non-goals, acceptance criteria
├── plan.md          # PLAN-<slug>: design, interfaces, verification plan (bugfix: written in plan-tasks)
├── tasks.md         # TASKS-<slug>: tasks with _Boundary and _Requirements (bugfix: written in plan-tasks)
├── target-docs.md   # handoff only: the proposal's Living Spec blueprint
├── reconcile.md     # written by spec-sync; resolved before completion (CAP-GOV-spec-rules)
├── envelopes/       # devkit envelopes (CAP-DLV-delivery-workflows)
└── decisions/       # devkit gate decision records
```

### 4.3 Skeletons

- **`spec.md`**: frontmatter `id: SPEC-<slug>`, `title`, optional `summary`, `status: planned`,
  `created: <bundle date>`, optional `namespace`, `related_capabilities: []`,
  `related_usecases: []`, then `workflow` from the binding. H1 `# [SPEC-<slug>] <title>`; sections
  `1. Problem Statement & Motivation`, `2. User Stories`, `3. Non-Goals` (a `Scope Excluded` placeholder),
  `4. Acceptance Criteria & Behavioral Contracts` (one placeholder `### [AC-01] <scenario>` with Given/When/Then
  lines) and, after a handoff, `5. Carried Proposal Contract` for proposal sections mixing validation scenarios with
  non-goals, then `Carried Proposal Notes` for leftover sections (numbered 5, or 6 after a carried contract).
- **`plan.md`**: `id: PLAN-<slug>`, `spec: SPEC-<slug>`; sections `1. Architecture Overview & Impact` (target area,
  blueprint reference), `2. Component Breakdown & Interface Contracts` (planned and excluded boundaries from a
  proposal), `3. Verification & Test Plan` (a placeholder line).
- **`tasks.md`**: `id: TASKS-<slug>`, `spec: SPEC-<slug>`, `plan: PLAN-<slug>`; one `Task 1.1` whose `_Boundary` is the
  owned boundary (else the target area) and whose `_Requirements:` line lists every acceptance criterion ID, so
  `RULE-task-coverage` holds.

Only `spec.md` has a status. Without a proposal, the problem statement is a placeholder and the target area is
`<target area>`.

### 4.4 Library

```python
from devkit_spec.features.proposals import SKELETON_MARKER, CreatedSpec, create_spec, mark_skeleton, spec_files

create_spec(root, "login-flow", workflow="sdd-spec-bugfix")  # CreatedSpec: id, dir, workflow, namespace, next_command, notices
create_spec(root, "rate-limits", namespace="api", summary="Defines request rate limits.", day=date(2026, 10, 13))
create_spec(root, "quotas", cwd=Path.cwd())  # the namespace of cwd when --namespace is omitted
```

`resolve_binding` (`devkit_spec.features.proposals.usecases.binding`) resolves and validates a workflow with devkit's `Workspace`
before anything is written; `DEFAULT_WORKFLOW` is `sdd-spec-feature`, `BUGFIX_WORKFLOW` `sdd-spec-bugfix`.

### 4.5 Spec Creation Codes

`0` success; `2` refused or failed. Notices do not change the exit code (warnings exit `1` under `--strict`).

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_SLUG_INVALID` | `ERROR` (`INPUT_ERROR`) | `SpecSlugError` | The slug keeps no letter or digit after normalization. |
| `SPEC_WRONG_BRANCH` | `ERROR` (`INPUT_ERROR`) | `SpecWrongBranchError` | In Git, the checkout is not on `dev-<slug>` (`CAP-DLV-spec-bundles#on-the-slugs-development-branch`); `[FIX]` starts or continues that branch. Nothing written. |
| `SPEC_EXISTS` | `ERROR` (`INPUT_ERROR`) | `SpecExistsError` | A document declares `SPEC-<slug>` or `PROP-<slug>` as its ID or an alias, a proposal of the slug exists, or the bundle directory exists; `[TARGET]` lists them. |
| `SPEC_WORKFLOW_INVALID` | `ERROR` (`INPUT_ERROR`) | `SpecWorkflowError` | An identified task lacks its default workflow, or `--workflow` names a workflow that does not resolve or validate, or a definition path other than the one discovered for its id; `[DETAIL]` carries devkit's code (`WORKFLOW_NOT_BINDABLE` for the latter). |
| `SPEC_WRITE_FAILED` | `ERROR` (`MAINTENANCE`) | `SpecWriteError` | A write failed; what was written is removed. When the roll-back was incomplete, `[DETAIL]` lists what could not be removed. |
| `SPEC_UNBOUND` | `NOTICE` | `SpecUnboundNotice` | Without task context, no `--workflow` (or `--task-kind feature`) and `sdd-spec-feature` is not available: `spec.md` is unbound. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | devkit's `ArgumentError` | `--namespace` is neither `global` nor registered, stripped `--summary` is empty, longer than 300 characters or not English, or `--task-kind` is given with `--workflow`, blank or outside `feature` and `bugfix` (`[TARGET] --task-kind`). |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `[tool.docs]` is malformed and the namespace is not `--namespace global` (it is validated or detected; `CAP-DOCS-namespaces`). |

### 4.6 Task graphs and handoffs

An unmarked checklist runs in file order. This legacy task has ordinal 1 and covers AC-01:

```markdown
- [ ] Publish the parser
  - **_Boundary**: `src/parser.py`
  - _Requirements: AC-01_
```

An active column-zero `## Wave` heading, a checklist title containing `[T-NN]`, or a graph-only `_Depends-On:`,
`_Exit-Check:` or `_Expected-Red:` field opts in the whole task section. Frontmatter, fenced examples and HTML
comments are inactive. Use consecutive, nonempty `## Wave N` sections starting at 1. Each checkbox belongs to a wave
and has exactly one spec-local task ID with at least two decimal digits. Use direct child list items for literal
boundaries, comma-separated AC IDs, exactly one dependency field and one or more nonempty exit commands, and at most
one optional `_Expected-Red:` field: one or more test IDs in backticks followed by `until T-NN`, naming a task of a
strictly later wave. Backticks preserve commas or parentheses inside a literal path. A dependency field contains
`none` or distinct task IDs from strictly earlier waves. A consumer of a shared interface depends on the task that
publishes the interface or its boundary test.

A non-final wave's exit commands stay within the between-wave tier
(`CAP-DLV-delivery-workflows#tiered-wave-release`); the project's complete verification goes on final-wave tasks.
An acceptance criterion that only the final complete set proves belongs to a final-wave task, the owner of the
output it covers when that task is in the final wave, whose exit command names that check; a verification-only task
whose boundary is the Unit directory is reserved.

```markdown
## Wave 1
- [ ] [T-01] Publish the parser
  - **_Boundary**: `src/parser.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: pytest tests/test_parser.py_
  - _Expected-Red: `tests/test_reader.py::test_old_api` until T-02_

## Wave 2
- [ ] [T-02] Update the reader
  - **_Boundary**: `src/reader.py`
  - _Requirements: AC-02_
  - _Depends-On: T-01_
  - _Exit-Check: pytest tests/test_reader.py_
```

Changing T-02's dependency to the undeclared `T-99` yields `SPEC_WAVE_GRAPH_INVALID`. Repair earlier work
inside its existing task boundary. If that cannot contain the repair, hold for Host disposition. Append a
follow-up only if it preserves dependency order and every retained ordinal.

The first active column-zero `## Wave handoffs` starts the append-only journal. An active checklist item or
level-two wave heading anywhere in the tail (including a second handoff section) is invalid. Use a column-zero
`### Wave N / attempt K — green`, `### Wave N / attempt K — red` or `### Wave N / attempt K — held` heading. N
names a declared wave. A `red` heading on the final declared wave is invalid. K is a positive decimal integer that
increases for that wave in append order. Duplicate pairs and malformed attempt headings are invalid. Fence quoted
checklists or headings. Record the starting HEAD, observed base and task IDs, then five non-checklist items in this
order:

1. Changes by file and task, marking exact tracked orchestrator-produced sync paths with `(sync output)`.
2. Plan deviations and their reasons, including any omitted, deferred or substituted `plan.md` commitment or task
   deliverable (`CAP-DLV-delivery-workflows#wave-deviations-recorded`). An in-intent substitution, whose purpose is
   met, appears here only.
3. Checks run and their results, plus unrun checks and their reasons.
4. Remaining issues, every deferred deliverable and every omission with an unmet purpose not yet cleared or disposed
   of, with its clearing task or `unassigned` (`CAP-DLV-delivery-workflows#owed-deliverables-carry-forward`), and
   every admitted expected failure not yet cleared, by test ID with its case (declared or recorded) and clearing
   task, carried forward from earlier handoffs (`CAP-DLV-delivery-workflows#declared-red-handoff`). A `green` entry
   carries a nonempty list when earlier `red` entries are not yet cleared and this wave added no failure; a `red`
   entry adds at least one.
5. Inputs for the next wave, disposition and any user question.

The handoff stays exception-only: it never restates an on-plan task.

The CLI checks the tail's structure. The orchestrator verifies the recorded evidence on release and restart
under `CAP-DLV-delivery-workflows`.

### 4.7 Wave check

```text
devkit spec wave check --unit <dir> [-w/--workspace-root <dir>] [--format text|json]
```

The read-only check requires a Unit inside the selected workspace with a readable UTF-8 `tasks.md`. Resolve a
relative Unit and literal boundaries against that workspace, which defaults to the devkit project containing
the current directory. Report workspace paths relative to that root.

The check validates graph structure and the handoff tail first, then path resolution, reservations and finally
same-wave overlap. Within each step it reports the first defect in declaration order. An `_Expected-Red:` field
whose clearing task is undeclared or not in a strictly later wave, and a `red` entry for the final declared wave,
are graph defects; because a clearing task may be declared later, clearing tasks are checked after the rest of the
task graph. For a new destination, resolve its existing ancestor through traversable symlinks before comparing
components. Distinct siblings such as `src/api` and `src/api2` are disjoint. Absolute paths, parent traversal, glob
patterns and ambiguous or escaping paths cannot be assigned.

Declaring the workspace root itself (`.`) is reserved. A leaf declaration must also be disjoint from the Unit
tree and the workspace-root entries `.devkit/`, `.claude/`, `.codex/`, `.agents/`, `AGENTS.md` and `CLAUDE.md`.
Equality, an ancestor and a descendant all intersect. The reservation covers the literal spelling and
resolvable backing destinations, including those of the Unit's `tasks.md`, `reconcile.md` and `envelopes/`.
A broken optional record retains its lexical reservation. Dispatch checks for indirect tool outputs belong to
`CAP-DLV-delivery-workflows`.

| Exit | Result or advisory code | Next action |
| --- | --- | --- |
| 0 | Text stdout `[WAVE_CHECK: valid]` or JSON stdout `{"status":"valid"}` | Proceed to dispatch checks. |
| 0 | Text stdout `[WAVE_CHECK: sequential]` or JSON stdout `{"status":"sequential"}` | Run the checklist in order. |
| 1 | `SPEC_WAVE_GRAPH_INVALID` | Correct the reported task, field, dependency or handoff-tail defect. |
| 1 | `SPEC_WAVE_PATH_ESCAPE` | Replace the named declaration with a resolvable literal path inside the workspace. |
| 1 | `SPEC_WAVE_RESERVED_OUTPUT` | Remove the named reservation from the leaf assignment and give its production to the orchestrator. |
| 1 | `SPEC_WAVE_OVERLAP` | Narrow the two named tasks' intersecting boundaries or move one to a later wave with a dependency. |
| 2 | `SPEC_WAVE_UNIT_UNREADABLE` | Supply a readable Unit with UTF-8 `tasks.md`. |

Success writes one stdout line. On failure, text mode leaves stdout empty and writes a coded advisory and
corrective action to stderr. JSON mode writes one stdout object with the sole key `error` and the value
`AdvisoryError.to_dict()`.

## Approach precondition

See `CAP-DLV-delivery-workflows`, Adaptive development applicability, for the optional
`--task-context JSON` and `create_spec` keyword `task_context`. The continuation and shared
refusals (`ARGUMENT_INVALID`, `TASK_APPROACH_UNRESOLVED`, `SPEC_LIFECYCLE_INACTIVE`) apply before writing.
