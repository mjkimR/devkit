# Payload per role

For optional notes see `.devkit/managed/development/context/working-context.md`. Add to permitted briefs:
“After loss reload development guidance. Within your read scope, run `uv run devkit context refresh` without input in the bound checkout.
Have the Host confirm or reissue the brief and reload approach and role guidance before acting.
Use `uv run devkit context refresh --confirm` for an independently verified assignment.”
Give `moonshot-designer` only the brief, without a reminder, note or receipt.

| Field | Content |
| :--- | :--- |
| `task_goal` | One goal |
| `relevant_files` | Files, AC, non-goals, ADRs |
| `settled_decisions` | **Purpose** and **Do not re-ask** by `.devkit/managed/development/context/settled-decisions.md`, for every role except `moonshot-designer`, settled proposal and PADR decisions included. For early Scout evidence give only known constraints and sources under **Do not re-ask** |
| `allowed_boundaries` | Declared read, write and denied paths |
| `changed_paths` | Review roles: `changed_paths` of `devkit spec worker inspect --format json`, or `git diff --no-renames --name-only <base> <head>` |
| `diff_scope` | Reviewers, workers and scouts get base and head. For a single snapshot pass its HEAD twice. |
| `expected_output_format` | Summary, comparison table, envelope or docs diff |

| Role | `relevant_files` | Also pass |
| --- | --- | --- |
| `scout` | Starting points | See Early Scout evidence below. For artifacts pass the `materials/` path and require full backticked document IDs |
| `challenger` | Proposal or spec, AC, non-goals, ADRs, capabilities and invariant documents as paths; at `high` the `scout` list | `activity-effort` |
| `code-reviewer` | `spec.md`, `plan.md`, `tasks.md`, touched capabilities, invariant documents and ADRs | Your check results; `activity-effort`; an ignored probe path inside the worktree for throwaway probe tests, preparing one if none exists, and this round's own subdirectory of it (e.g. `<probe path>/review-NN/`), or for a lens leaf its lens's subdirectory within it |
| `ux-reviewer` | The Screens drafts (`spec.md` or `target-docs.md`), the use cases they list, `docs/reference/background/ux-objects.md` and selected namespace `docs/packages/<name>/reference/background/ux-objects.md` when they exist, the linked Evidence | Round (at most two), prior envelope, last commit and any uncommitted draft |
| `triage` | The open-feedback listing (`devkit docs list feedback --status open --all-namespaces -n 0`) or the user's named subset | The clean base HEAD as `diff_scope.head` |
| `decomposer` | The draft's directory (`proposal.md`, `target-docs.md`, `decisions/`, `envelopes/`, `materials/`) and its `devkit docs refs PROP-<slug> --direction in -n 0` listing | The clean base HEAD as `diff_scope.head`; the trigger (`needs_decompose`, the user's request, a screen that found separate goals); the parent's milestone; edges the user waived |
| `reconcile-reviewer` | `spec.md`, `reconcile.md`, the deciding review envelope, the docs `devkit docs refs <ID> --direction in` lists | `activity-effort` |
| `implementer` | Current interface, prior wave handoff and ACs | Absolute worktree, baseline HEAD, wave and task IDs, literal edit paths (including the leaf's own ignored scratch directory `<probe path>/<task ID>/`), reserved outputs and permitted read-only checks, including `uv run --frozen devkit get-context development` and reading `.devkit/managed/development/context/sdd.md`; write every `uv` command as `uv run --frozen`. Pass the carried expected-failure list by test ID with its clearing task, marked not to be fixed unless the leaf's task clears it. Name the file editor as the way to edit and give absolute paths, also for a sibling worktree (`<parent>/<repo>-wt-<branch>/src/app.py`); never ask for shell edits, and say which writes need the host's approval. Keep the **Do not re-ask** block in the brief. Require actual paths by task, checks/results, deviations and blockers. |
| `development-worker` | `spec.md`, code and existing `plan.md` and `tasks.md` | Absolute worktree path; write scope (unit directory, `_Boundary:` paths, reconcile targets); checks to run; `activity-effort`; a recovery request for an open problem |
| `git-operator` | Current CLI/Git observations and the requested operation | Every field of the `git-operator` role contract's Input. Repeat every job; a preparation list of `prepare-worktree` items repeats every field per item. Use native identity continuation per the orchestration dispatch reference. |
| `planning-worker` | Proposal and starting points | Absolute worktree path; the proposal directory as write scope (on the turn that moves legacy `[planned: PROP-<slug>]` rules into `target-docs.md`, also the capability files holding them, and inspect with `--scope` naming both); `activity-effort`; the rewritten answers, each naming who decided it (`by: user`, `host` or `policy`) |

For a later reviewer round at `high`, also pass the earlier rounds' envelope files and set `diff_scope` to the fixes since the previous round (the `spec` skill's `references/review-loop.md`).

## Early Scout evidence

In SDD the Host or current activity worker can ask a Scout directly for evidence before completing lookup.
Use `spec-delegate` where permitted. Search yourself when that fits the effort and assignment.

1. Give **Purpose** and list known constraints under **Do not re-ask**, with any known sources. Mark the
   question open by actor, entry and effect. No decision list or claim of absence is needed.
2. Separate starting points from allowed read roots. Include the role and required guidance in scope.
   Pin the worktree and HEAD. Specify the commit or the working tree including pre-existing edits.
   Request only evidence, without decisions, delegation, writes or artifacts.
   If no lead is known, start from the affected entry.

Supply the absolute role file path separately.
Example for a single snapshot, with paths relative to the pinned worktree:

```text
task_goal: Early evidence at the pinned commit only. May a customer cancel without a fee at checkout after dispatch?
Purpose: Keep customers' cancellation rights when checkout changes.
Do not re-ask: Keep existing fees where due (user in this task). Dispatch exception open.
relevant_files: src/checkout.py
allowed_boundaries: Read docs/, src/checkout.py and .devkit/managed/ for guidance. No writes or delegation.
diff_scope: base and head both <HEAD SHA>
expected_output_format: Scout envelope with the clauses for checkout and any exception or gap.
```

## Developer readings

1. For initial specification and planning, use the available criteria and originals. A feature skeleton or
   a spec-only bugfix needs no finished links yet. Assign discovery of uncovered choices at `specify` or
   `characterize` and require the author to complete the links before implementation or reproduction.
2. For implementation or reproduction, follow the task’s `_Requirements:` IDs through `spec.md` §4 and `plan.md` §§1 and 6.
3. In either case, under **Do not re-ask**, give only the applicable IDs, triggers, protected outcomes, accepted costs, open
   choices, original clauses to read before editing and checks.
   For assessed options, distinguish the commitment from open means. Give the current execution limit,
   adoption conditions and evidence gaps separately from **Do not re-ask**.
4. Check that the developer can open each original within the permitted read scope.
   If a source or link is missing, follow “Before a Unit edit” in `.devkit/managed/development/context/settled-decisions.md`.
5. Ask for the clauses applied and check results in the return.

## Lens leaves

Read this when one pass runs as concurrent lens leaves (the `spec` skill's `references/lens-fan-out.md`).

- Give every leaf the same role, stage, `activity-effort`, `diff_scope` base and head, shared contracts, earlier-round
  evidence and check results; add only its lens name and the procedure items it owns.
- Rerun missing or stale checks before dispatch, so leaves read your results and rerun none.
- Tell each leaf to follow evidence across the whole `diff_scope` range and its contracts, and to report a defect it
  sees outside its lens.
- Give a `code-reviewer` lens its own subdirectory of the round's probe path (e.g. `<probe path>/review-NN/contract/`);
  no sibling reads it. Give a lens rerun a fresh subdirectory (e.g. `<probe path>/review-NN/contract-rerun-1/`), never
  the failed attempt's.

## Workers

For each Planning or Development dispatch, including retries and handoffs:

1. Verify `devkit spec policy --task-context JSON` before dispatch.
2. Pass the original `task` and the `task_context` continuation with all attributable evidence.
   Include the project, original request, live work identity, Unit and worktree.
3. Require the worker to verify the same active SDD task in its assigned checkout before acting.

- Pass the worker the required native check commands and coverage; it runs them synchronously in its assigned
  worktree, including necessary selective E2E, and returns source-specific evidence. Keep Host exec launch, wait,
  cleanup and integrated-result acceptance out of worker payloads. The orchestrated-mode Host owns those steps
  after landing; sharing a worktree or inherited instructions does not transfer that responsibility.
- Name initial declared paths and explicit denied paths separately for Development.
- Set the `diff_scope` base to the unit's last accepted head.
- Name absolute paths for nested-role reads (the worktree's own startup skills and instructions and the effective role contract): a host skill catalog can list another checkout's copies. A generic native call also gets the absolute effective contract path and the emulation assumption.
- If a `_Boundary:` includes a bundle source the project selects, the write scope admits, as a class, every tracked path `devkit sync` writes in the worktree after the change (seeded files, projected files, `.devkit/installation.json` and the managed `AGENTS.md` block), not only what `devkit sync --check` lists before the change: the worker runs the sync the change implies and records each output. `.devkit/managed/` is ignored and never a write path.
- A payload that delegates a cross-feature design choice either names in the write scope the architecture declaration the project's dependency check reads, limited to its feature edge entries, or states that a new feature edge is out of scope: any option may need a new edge, and the check refuses an undeclared one at commit.
- Never ask a worker to delete a scratch file or fixture it created: authored scratch files stay in the ignored path inside the worktree, and removing the worktree (`devkit worktree finish` or integration cleanup) cleans them.
- Add linked open source feedback to the write scope, by its actual path, only when the worker fixes it directly; otherwise update it yourself at completion.
- Add each document the change forces to repair as an exact write path limited to that repair:
  - Before a move or deletion: each document linking to the target (link repair only).
  - An ADR the handoff promoted supersedes another ADR in part and announces a rewording of that ADR's body: the
    superseded ADR (rewording only). Its "Superseded in part" line must repeat the superseder's statement and cannot
    carry the rewording.
  - An ADR the handoff promoted cites a rule draft of the spec's `target-docs.md` by its bold name: that ADR
    (reference repair only). The worker rewrites those citations to the rule IDs it writes (`spec-sync` step 1).
- Name the official documentation the work needs as read authority, separate from any mutation authority; if the worker cannot read it, supply the verified content.
- Planning: when the turn needs newer base IDs or CLI features, refresh the branch and installed instructions first (the worker never merges). Name an ignored probe path inside the assigned worktree, preparing one if none exists.
- If a probe creates its own Python project or devkit installation under the probe path, use a plain venv
  (`uv venv`, `uv pip install`), create its `.devkit/` first and set `GIT_CEILING_DIRECTORIES` to the probe directory:
  `uv init` there joins the repository's uv workspace and edits the tracked `pyproject.toml` and `uv.lock`.
