# Worker records: questions, answers, problems and resolutions

Read when a Planning or Development run ends, when you process a run's questions or problem, or when `devkit workflow next` or `devkit workflow envelope check` prints `[PENDING_QUESTION]` or `[BLOCKED]` (session: no records). As the orchestrator recording a wave attempt in `tasks.md`, read "Recording a wave attempt"; workers skip it.

One run leaves one `worker` envelope holding its questions and its problem; another actor's later action is a separate envelope naming it: an `answer` (`--answers-to`) or a `resolution` (`--resolves`). There is no separate question or problem kind.

## 1. The `worker` envelope (one per run)

Every run ends with exactly one, whether it completed, waits for answers or stopped on a problem. A worker writes its own; in `direct` mode you write it when you stop for the user or end the activity. A pause without a question or problem records `completed` with the pending step in its summary.

In `direct` mode this is your one `worker` envelope per run, with no exemption and no second one. Write an `answer` envelope only for a recorded question (§2), never for direction that answers none.

```bash
devkit workflow envelope worker --unit <dir> --stage <stage> --summary "<what this run did>" \
  --effort <low|medium|high> --check tests="PASS 14/14" --head <last work commit>
```

- `--stage` is the stage `devkit workflow next` names after the run's other records; `--effort` is the only record of the applied effort.
- **Final Planning return**: when `next` prints `[STAGE: - complete=yes]` while `proposal.md` is still `reviewing` (under `plan-accept = "auto"` before any acceptance ran), record the `worker` envelope at `direction-handoff`, never `handoff` or `-`: open questions recorded there hold `plan-accept`. The run records no acceptance or handoff effect; `devkit spec proposal accept-plan` does.
- `--head` is `git -C <worktree> rev-parse HEAD` after the last work commit; the commit that adds the envelope is the run's final HEAD.
- **Development scope extensions**: optional `--scope-extensions-file <file|->` is a YAML list of
  `{path, task, reason, requirements}`: exact repository-relative file, positive checklist scanner task ordinal,
  nonempty single-line reason without parentheses, nonempty AC ID list owned by that task. Commit
  `(scope extension: <reason>)` on the owning `_Boundary:` with the first source change, then mirror it in this sole
  final/emergency record.
- **Questions**: add `--questions-file -`, a YAML list of `id`, `title`, `prompt`, `context` (briefly, what the answer decides and what it rests on, for the Host that answers or restates it; the question request's `context` field), `options` (`{id, description, recommended}`, one recommended) and `allow_note`. An option that depends on a condition also states what holds when it does not.
- **Problem**: add `--problem "<cause>" --tried "<attempt>" --recovery "<recommended recovery>"`; `--status needs_input` when only the user can decide. A problem breaks the agreed goal, scope or contract or cannot be solved; a choice you can make, or waiting for answers, is not one.
- **Emergency commit**: when safe staging is possible, a run that stops on a problem commits its admitted unfinished work with the envelope. Only this commit may use `git commit --no-verify`, and only on ordinary commit-gate refusal of the unfinished files, never for sandbox or approval denial; name each skipped check in `--tried`.
- If the record or commit itself is denied, stop, preserve the state and return `failed` with the actual last commit, dirty paths and the absent/uncommitted record or commit; never invent a committed envelope.
- A malformed `worker` envelope holds the unit like a problem: fix the file.

### Host approvals

Every worker and the `git-operator` follow this section; their contracts point here.

- On Codex, `workspace-write` confines no path to the assigned scope. Respect the host filesystem limits. Change no approval policy or host setting; a worker also inherits the session model and reasoning effort.
- On Codex, request a separate approval for each operation outside sandbox access (sibling-worktree writes, shared Git, network for verification), naming the operation, target and reason; use no broad persistent prefix, and take no earlier grant as later permission.
- On any refused or unavailable approval, on every host, stop that operation and preserve the state; never reroute through another tool, path, process, broader request or setting.

## Recording a wave attempt (orchestrator only)

Workers skip this section.


1. After all leaves stop, reconcile every return with its admitted files, including both rename endpoints and untracked files. Use independent writer attribution when available. Record the limits of union-only inspection when a sibling could have edited an admitted file.
2. Under the first active column-zero `## Wave handoffs` in `tasks.md`, append `### Wave N / attempt K — green`, `### Wave N / attempt K — red` or `### Wave N / attempt K — held`; record `red` only when the wave adds an admitted failing test (carried failures alone record `green` with the list in item 4), and never on the final declared wave. Use an increasing, unique positive attempt number for the declared wave. Record starting HEAD, observed base and task IDs, followed by five numbered non-checklist items in order:
   1. Changes by file and task.
   2. Plan deviations and reasons, including any omitted, deferred or substituted `plan.md` commitment or task deliverable.
   3. Checks run and results, plus unrun checks and reasons.
   4. Remaining issues; every deferred deliverable and every omission with an unmet purpose not yet cleared by a task or disposed of by an `answer` entry, a `resolution` or a follow-up feedback or draft proposal ID, each with its clearing task or `unassigned`; and every admitted expected failure not yet cleared, by test ID with its case (declared or recorded) and clearing task; all carried forward from earlier handoffs. An in-intent substitution whose purpose is met stays in item 2 only.
   5. Next-wave inputs, disposition and any user question.

   Keep the handoff exception-only: never restate an on-plan task.
3. Fence quoted checklists. Keep committed entries intact. Only the orchestrator checks off verified tasks and commits the `green` or `red` entry with its source, after the wave's check tier passes on the final combined tree or fails only on admitted tests. A `red` entry releases dependents with its list of expected failures. A held entry grants no release. Use one worker envelope for the whole turn.
4. On unexplained outside-scope changes, stop writers, preserve actual files and report the paths. Invalidate wave checks and hold dependent dispatch. Never stage the foreign path, automatically revert it or widen scope retroactively. Retry only after authorized repair and verification.
5. If dirt remains at turn end, report blocked/failed with last committed HEAD, dirty paths and status of the sole problem envelope. Limit any emergency commit to admitted paths and that envelope. If safe staging is impossible, preserve the worktree and report the absent or uncommitted record.
6. As Host, retain the checkout on `SPEC_WORKER_WORKTREE_DIRTY` and reject a committed outside path on `SPEC_WORKER_SCOPE_OUTSIDE`. Require a clean, in-scope range and resolution of recorded problems before acceptance. On restart use the [wave recovery procedure](../../spec-orchestrate/references/recovery.md).

## 2. Answers

Unanswered questions hold the gates from the run's stage on and the handoff until an `answer` envelope answers them; `devkit workflow answer` does not.

- As Host, answer a delegated worker's question yourself (`by: host`) when a settled decision covers it or the authority you hold settles it: in Planning, the proposal's stated drivers or the user's settled decisions rank its options; in Development, the answer stays inside the agreed goal, scope, contract and acceptance criteria.
- As Host, put to the user every other question: one that changes goal, scope, contract or acceptance criteria, a `Direction tradeoff:` question, one carrying a `challenger` `Decision needed:` finding, an approval-boundary decision, and a choice that needs the user's preference or knowledge the records do not hold. When in doubt, ask.
- As Host, ask the user all their questions in one round, with options and the recommendation. The recording run writes your answers in the same `answer` envelope as the user's.
- The run that processes the answers records them first in a commit of its own, then folds the decisions into the documents in a separate commit. In `orchestrated` mode the new worker writes the record from your rewritten answers; in `direct` mode you write it:

```bash
devkit workflow envelope answer --unit <dir> --stage <stage> --summary "q1, q2 decided" \
  --answers-to worker-NN.yaml --answers-file -    # - { question: q1, choice: a, decision: "...", constraints: [...], by: user }
```

- If the user's answer covers later cases, the run that folds it writes the Intent record once, by "Answer and keep the answer" in `.devkit/managed/development/context/settled-decisions.md`, and its `decision` names that record by key and any required ADR or PADR by ID.
- One decision sentence per question; `choice: null` for an answer outside the options; `constraints` only for what the answer adds.
- Close a question a re-plan supersedes with `choice: null`, the reason as the decision and `by: host`.
- Name who decided each answer in its `by`: `user` for the user's decision, `host` for the Host's own decision within approved scope, `policy` for one a policy settles. The Host's rewritten answers name `by` per answer, and the recording run copies it; there is no `--by` flag.
- Only the user answers a question titled `Direction tradeoff:`: its answer carries `by: user`, except the `choice: null` closures of a return to Backlog for decomposition and of a question a re-plan supersedes (`by: host`); while it is open it holds `plan-accept`, also under `plan-accept = "auto"`. If a settled decision that the run missed ranks its options, close it with `choice: null` and `by: host`, naming that decision.
- A decision that settles one of the run's `assumptions` goes into `--settle N=<decision>` (`N` its 1-based position), not `constraints`.
- When a return to Backlog for decomposition ends the Planning, close every open question the same way (`choice: null`, the reason as the decision) in the commit that ends it. A rejection closes none: its records go with the discarded Planning branch, and its reason is in the rejection commit.
- An ambiguous answer becomes a new question, never a guess.
- To correct a recorded answer, write a later `answer` envelope for the same `worker` envelope whose summary names the corrected record (`"q3 corrected; corrects answer-01.yaml"`); never edit the earlier one.
- Direction that answers no recorded question goes into the documents and the next worker summary, without an `answer` envelope.

## 3. Problems and resolutions

`[BLOCKED: ...]` means a problem has no `resolution` naming it. It holds the gates from the problem's stage on and the handoff; `devkit workflow next` still names the stage where recovery runs. Only a `resolution` clears it.

- As Host, decide the recovery inside the approved scope: fix or revert yourself (`git revert`, never reset), or send a new worker the recovery request. A recovery that needs the scope changed goes to the user and a close ([close](depth-and-close.md#close)).
- Record a problem you find yourself in your own `worker` envelope (`--problem`).
- Whoever fixed it writes the resolution in the same commit as the fix; one who could not writes none:

```bash
devkit workflow envelope resolution --unit <dir> --resolves worker-NN.yaml \
  --summary "<what was done and why it resolves the problem>"
```

Before merging a pull request, run `devkit workflow envelope check --unit <dir> --format json` on its head and merge only with `"blocked": false` and no `pending_questions`.
