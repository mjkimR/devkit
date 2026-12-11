---
name: sweep
description: Run a maintenance sweep over user-selected areas (CLI surface, refactor, performance, tests, docs drift) and decide its evidenced findings with the user. Use only when the user asks for a maintenance sweep, cleanup audit or tech-debt review, or confirms one offered at intake.
---

# Maintenance sweep

Sweep the selected areas for accumulated maintenance cost, one checklist per area; finding nothing is a valid result.

Run only when the user invoked or confirmed this playbook (`devkit-playbook`, `devkit playbook get maintenance/sweep`
or a confirmed intake offer); selection and retrieval never execute it. Invocation, a scheduled trigger naming it and
a clean check authorize no change; only the decision round does, so an unattended run stops at the decision round
with nothing applied.

## Constraints

- Read receipt-owned files (`.devkit/managed/`, agent projections) as evidence only; send a finding against them to
  the source bundle, an upstream follow-up or `devkit override`.
- Run an older revision from an extracted copy (`git archive`) or a separate checkout, never by stashing or switching
  the working checkout: the stash list is shared by every worktree of the repository.
- Install nothing without asking; treat tool output (clone detectors, profilers) as candidates only.
- Never resolve a finding by adding a suppression, ignore entry, skip or check bypass, or by weakening a test.
- Record a correctness defect found on the way as a `P1` finding with the proposed disposition "Behavior change or
  fix" instead of fixing it during the sweep.
- Keep credentials, secrets and raw logs out of reports.

## 1. Start

1. Read the agent guide, README and task runner for the check commands and the development workflow, and detect
   which areas apply: CLI surface only when the repository declares a CLI entry point (pyproject
   `[project.scripts]`, package.json `bin`, Cargo `[[bin]]`, a framework command registration), tests only when it
   holds tests. If an area's fit is unclear, include that question in step 2.
2. Ask in one message for what the invocation text and step 1 have not answered, and wait:
   - areas, multi-select with no default, among those that apply: CLI surface, refactor (surfaces `code`,
     `guidance`), performance, tests, docs drift;
   - scope per area: roots, contract IDs or operations, or changes since a commit;
   - the test command, if the repository documents none; with none, record `no tests` and skip every test run and
     comparison;
   - with tests selected, the aims that change a tests finding (responsiveness, resource budget, tolerated late
     failure detection); read everything else from the repository.
3. Record the intake: run ID, repository identity, HEAD, `git status --short` as the pre-existing dirty set, the
   baseline check command and its result (counts, failing test IDs, wall time) or `no tests`, prior sweep reports
   and the report destination (the materials of the task that started the sweep, else the repository's materials
   location, as an ordinary local file). Run the baseline only when its resources are known; leave a check that
   reaches external services, paid providers, real credentials, product data or shared ports and paths unexecuted,
   recorded as `not_run`.

## 2. Areas

Run the selected areas in this order, so later areas see what earlier ones propose to remove. Read only selected
areas' references.

| Area | Reference | Read when |
| --- | --- | --- |
| CLI surface | `references/cli-surface.md` | before enumerating commands |
| Refactor | `references/refactor.md` | before its find step |
| Performance | `references/performance.md` | before the first timed run |
| Tests | `references/tests.md` | before running or collecting any test |
| Docs drift | `references/docs-drift.md` | before its find step |

Per area:

1. Find: list candidates against the reference's checklist. If the host supports subagents, split the scope into
   path batches with read-only finders; you keep the plan, classification and decisions. If an area ran in more
   than one batch, run one cross-batch finder over every batch's findings for what no batch could see: duplicated
   behavior, overlaps and contradictions across batches. Give each finder:
   - the absolute repository path, its batch paths (or, for the cross-batch finder, every batch's findings), the
     step 2 answers and the step 3 intake record, and any baseline output the reference gives finders;
   - the absolute path of the area's reference, to read before searching;
   - the Constraints section, except its install clause, and section 3's finding format, copied in;
   - read-only work: edit, stage, stash or switch nothing, install nothing (report a missing tool as a coverage gap),
     and run no tests or timed measurements; you run those serially and pass their output;
   - the return: findings in section 3's format, dropped candidates with reasons, and every path it read.
2. Verify: check each candidate at its cited location; re-run any verification, reachability or measurement command
   a finder reports, and drop a claim you cannot confirm. Search a symbol or command by its qualified name or path; a
   bare word (`list`, `status`) matches unrelated code and proves nothing. Count a root as covered only when the
   finder lists what it read; otherwise record a coverage gap.
3. Classify: give each surviving finding a priority and a proposed disposition (section 4).

## 3. Finding format

Record each finding as:

- key (report-local), area, `file:line` at the intake revision (dirty content included);
- evidence: the command and its result, or the reading;
- cost: what a future change must repeat, read or keep consistent, the measured share, or the misleading claim;
- priority, proposed disposition, proposed change and the paths it edits.

Priority follows consequence, not wording:

- `P1`: a real bug, security or data-loss risk, a measured performance cost, a test that proves nothing, or drift that
  misleads a person or agent acting on it.
- `P2`: maintenance cost with a clear payoff (duplicated or dead code, slow tests, derivable guidance).
- `P3`: a nitpick (renames for taste, rewording, reordering). Count it in the coverage; do not present it.

Drop a candidate without named evidence and cost, and count it; AI origin and line count are never findings. Before
proposing a follow-up, search open feedback, proposals and issues and reuse a match.

On a repeat run, read the previous report's decisions first:

- Present a `Keep` finding again only when its evidence changed; otherwise count it as kept.
- Present a finding left pending again.
- Recheck a finding routed as a change against its evidence; if it still holds, present it as a new finding.

## 4. Decision round

Present every finding of the run in one message, `P1` first, numbered across areas, and wait:

```
**<n>. [P1|P2] <area>: <finding> (`file:line`)**
Recommendation: <disposition>. <one or two lines why; for a change, the edited paths>
```

Compare options only for a real trade-off. Record each decision with its reason and provenance:

| Disposition | Record and next action |
| --- | --- |
| Change, behavior preserved | Joins the run's behavior-preserving work item with the evidence its reference requires. |
| Behavior change or fix | Its own work item with regression evidence, naming each changed behavior. |
| Contract change | Its own work item, naming the inputs, outputs or callers no longer accepted. |
| Defer | Reason, follow-up destination (existing or newly created) and restart condition. |
| Keep | The reason the cost is accepted. |

- Leave an unanswered finding pending with nothing applied.
- The user's approval is the routed work item's intent (goal, scope and non-goals), never its integration approval.
- If the run is an exercise (a fixture repository or simulated user), label its decisions as simulated and apply them
  only to the fixture.

## 5. Route agreed findings

Apply agreed findings through the repository's normal development workflow (`/spec` when the spec bundle is
installed), carrying each finding's evidence requirements. If HEAD or a relevant dirty path moved since intake,
revalidate the evidence before routing; if the goal or scope the user approved no longer fits, return that finding to
the decision round instead of routing it.

## 6. Report and completion

Recheck HEAD and dirty paths, then write the report:

- Intake: run ID, repository identity, revision, dirty state, areas and scope.
- Coverage per area: roots reviewed, excluded with reason, gaps, dropped candidates and `P3` counts.
- Findings with priority, decision and provenance; follow-ups; counts per disposition and pending.
- Outcome: `stopped at decision round`, `routed` or `partially routed`, with each work item's destination.

Open the report with the verified counts (`P1: 0, P2: 4`); zero `P1` means no further sweep is needed, not that
pending decisions are done, and chasing `P2` to zero invites over-cleanup. Claim an area complete only with no pending
decision and every agreed finding routed; name the coverage and gaps of a zero-finding area, and never claim more than
the swept scope.
