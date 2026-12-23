# Worker results

Read the last accepted head section before briefing a worker. On return, validate the range below. Record formats, questions, answers, problems, resolutions and permission failures: the `spec` skill's `references/worker-records.md`. Never write a worker's records for it.

## The last accepted head

A worker's range starts at the unit's last accepted head:

- Not blocked: the worktree's HEAD when you spawn the worker, after your own commits.
- Blocked: the head its blocked range started from, never the current HEAD, so the rejected commits stay in the range.
- Unaccountable after context loss: the branch's merge base with the base branch.

## Validate

For a committed return, default to `devkit spec worker inspect --format json` in the worker worktree.
For ordinary returns you may use equivalent manual checks of the range, records, worktree, rules and workflow.
The Host decides acceptance against the criteria below.

- Require `pass` for every status in `checks`. Even at exit 0, hold the range on `not-run`.
- If the worker worktree is dirty or the return failed, hold the range. For a problem return, audit paths only.
- Correct derived inputs with `--base`, `--head`, `--unit` or `--base-checkout` against your record.
- `--scope`/`--scope-file` replace derived scope, never union with it, and exclude `--scope-add`.
- If a Planning turn adds a follow-up draft, verify payload and role authority before including both directories.
  Run `devkit spec worker inspect --format json --scope <proposal dir> --scope <follow-up proposal dir>`.
- Cumulative rules use the independent `rules_base`, derived from the recorded base-branch merge base; `--rules-base` overrides only that input. Inspect its value and source (a manual `audit-base-fallback` when no base branch is recorded).
- Absent optional reconcile adds no scope. Malformed reconcile leaves scope `not-run`.
- Pass `base`, `head` and `changed_paths` to read-only reviewers, and retain `rules_base` with the rules evidence.

The range from `<accepted>` to the returned final HEAD `<returned>` (the commit that holds the `worker` envelope) passes when:

- `<accepted>` and the envelope's `diff_scope.head` are ancestors of `<returned>`, and the worktree's HEAD is `<returned>`.
- `<returned>` adds this turn's `worker` envelope, absent at `<accepted>`: a turn committed in the base checkout fails here, since inspection derives its head from the branch's latest envelope.
- Every path of `git -C <worktree> diff --name-only <accepted> <returned>` is in declared scope, an admitted recorded adjacent extension or the independent sync-output class, the worker's records included; envelopes you committed since `<accepted>` are exempt only while unchanged since your commit.
- Each recorded adjacent extension has its evidence (P1 and P2 are the review severities of the `spec` skill's
  `references/review-loop.md`):
  - Compare `(scope extension: <reason>)`, its owning positive checklist task ordinal and AC with `scope_extensions`
    in committed worker records. Prior-turn records support retained annotations, and the highest worker sequence
    wins repeated paths; historical records alone add no scope, so the annotation must still exist.
  - Confirm the annotation/reason accompanies the first source commit and that review covered necessity, adjacency
    as the `development-worker` contract's Write boundaries define it (derived reference documents included),
    explicit denies, protected classes and test strength.
  - Treat missing evidence as P2; denied/non-adjacent/out-of-goal writes are P1 and block the range. Re-verify
    metadata changed after review. Check new unannotated boundaries against the payload/task diff.
- Require structural agreement of annotations, records, tasks and ACs (`checks.scope_extensions`).
  Check semantic adjacency and custom protected paths yourself.
  Before a scope override, verify the evidence and include admitted extensions in the complete scope.
- The worktree is clean.
- The unit's checks pass on `<returned>`, confirmed by CI or a rerun.
- Each `(sync output)` entry the sequential boundaries or wave handoffs in `tasks.md` gained between `<accepted>` and `<returned>` passes only when you confirm all of these (`devkit spec worker inspect` derives its scope from `_Boundary:` at `<returned>`, so its scope pass is no evidence for that entry):
  - the worker's `sync_start` check is `PASS exit=0`;
  - `devkit sync --check` exits `0` on `<returned>`;
  - the path is under `seeded` or `files` in the returned head's `.devkit/installation.json`, is `.devkit/installation.json` itself, or is the file that holds the managed guidance block (`AGENTS.md`; the receipt records that block only as a hash).

- For a wave graph, check derived paths against the payload and extension evidence. Match handoff item 1 and the worker summary to the diff before using `--scope-add` for verified orchestrator changes missing from the derived scope.
  - For a manual registration, verify that the initial payload expressly authorized the exact edit, no deny applies and the diff matches `plan.md`. For example, use `--scope-add .devkit/architecture.toml` only for that declared registration.
  - For other paths outside declared scope and admitted extensions, require a tracked sync output verified by all three provenance checks above.
  - Reject unexplained paths. Keep leaf `_Boundary:` declarations unchanged.
  - If verified wave paths are missing from derived scope, a rerun is required even after manual checks.
    Run `devkit spec worker inspect --format json --scope-add <path>` with one flag per verified path.
    Require `host-added` entries and passing `checks.scope` and `checks.scope_extensions`.

Base advances (yours, another session's or an unknown author's) never block the range, and validation needs no base merge first; inspection's `base_checkout` is information you compare with nothing. A dirty base checkout still stops handoff and integration. Accepted residual: a worker commit made on the base branch through a wrong cwd, with the rest of its turn on its branch, passes every condition.

When validating a worker that orchestrated waves, check the handoffs against the actual range. A held wave grants no release. If concurrent emulated-host leaves contributed, verify the independent whole-spec code review even at low effort. Count one worker envelope for the turn across all wave attempts.

## Accept or block

- **Accept**: the next spawn starts from the accepted HEAD. Scope publication and ACKs are not worker duties.
- **Failed without a committed envelope** (dirty or uncommitted, e.g. a denied record or commit): block it. Inspect the actual HEAD and status against the scope, preserve the partial state, never commit its dirty paths as your own, and record the failure in your own envelope when permitted.
- **Block**:
  1. Record the violation as your own `worker` envelope at the stage `devkit workflow next --unit <dir>` names, one finding per violation:
     ```bash
     devkit workflow envelope worker --unit <dir> --stage <stage> --effort <activity-effort> --problem "<the committed range breaks its boundary or checks>" --recovery "<what must change>" --findings-file - --base <accepted> --head <returned>
     ```
  2. Commit it first. Never reset or amend; keep a pull request open and blocked.
  3. Fix it yourself or send a new worker the recovery request (a revert commit for an out-of-scope change); whoever fixes it commits the `resolution`.
  4. Validate again from the same last accepted head.

## Questions

Answer each question your held authority settles yourself and restate the rest for the user in one round (what each decides, why now, where each option leads), by the `spec` skill's `references/worker-records.md` §2. Then hand all rewritten answers to a new worker, each naming who decided it (`by: user`, `host` or `policy`).
