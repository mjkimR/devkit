---
name: code-sweep
description: >-
  Runs a maintenance sweep over user-selected areas (MCP tool surface, CLI
  surface, code cleanup and refactoring including AI slop, performance, tests,
  docs drift, docs compression, docs splitting), verifies and prioritizes the
  findings and decides them with the user in one round, applying nothing. Use
  only when the user explicitly invokes /code-sweep or $code-sweep.
---

# Code sweep

Sweep the selected areas for accumulated maintenance cost, one checklist per area; finding nothing is a valid result.

Run only when the user explicitly invokes this skill, also when the user invokes it after an agent offered it.
Selection, an offer, invocation, a scheduled trigger naming it and a clean check authorize no change. This skill finds,
verifies, prioritizes and records decisions; it applies no change itself, so an unattended run stops at the decision
round with nothing applied.

## Constraints

- If the repository has `.devkit/`, treat `.devkit/managed/` and projected agent files (skills, subagents and
  guidance blocks that `devkit sync` writes) as read-only evidence; state a finding about them against the source
  bundle or `devkit override`.
- Run `devkit rules check` and `devkit docs` only when the `devkit` command is installed; otherwise check by hand or
  record a coverage gap.
- Edit, stage, commit, stash or switch nothing; the run report is the only file this skill writes. Run an older
  revision from an extracted copy (`git archive`) or a separate checkout: the stash list is shared by every worktree.
- Install nothing without asking; treat tool output (clone detectors, profilers, dead-code tools) as candidates only.
- Never resolve a finding by adding a suppression, ignore entry, skip or check bypass, or by weakening a test.
- Record a correctness defect found on the way as a `P1` finding with the proposed disposition "Behavior change or
  fix" instead of fixing it during the sweep.
- Keep credentials, secrets and raw logs out of the report.

## 1. Start

1. Read the agent guide, README and task runner for the check commands, and detect which areas apply: MCP surface
   only when `rg -l -g '!*.md' 'FastMCP\(|McpServer\(|@\w+\.tool\b|@\w+\.list_tools|\.add_tool\(|registerTool\(|ListToolsRequestSchema'`
   finds the repository's own MCP server; CLI surface only when the repository declares a CLI entry point (pyproject
   `[project.scripts]`, package.json `bin`, Cargo `[[bin]]`, a framework command registration); tests only when it
   holds tests. If an area's fit is unclear, include that question in step 2.
2. Ask in one message for what the invocation text and step 1 have not answered, and wait:
   - areas, multi-select with no default, among those that apply: MCP surface, CLI surface, cleanup (surfaces
     `code`, `guidance`), performance, tests, docs drift, docs compress, docs split;
   - scope per area: roots, contract IDs or operations, or changes since a commit;
   - the test command, if the repository documents none; with none, record `no tests` and skip every test run and
     comparison;
   - with tests selected, the aims that change a tests finding (responsiveness, resource budget, tolerated late
     failure detection); read everything else from the repository;
   - the report path, if the repository has no materials location (a documented directory for working materials,
     such as `docs/materials/`).
3. Record the intake: run ID, repository identity, HEAD, `git status --short` as the pre-existing dirty set, the
   baseline check command and its result (counts, failing test IDs, wall time) or `no tests`, prior sweep reports
   and the report destination. Run the baseline only when its resources are known; leave a check that reaches
   external services, paid providers, real credentials, product data or shared ports and paths unexecuted, recorded
   as `not_run`.

## 2. Areas

Run the selected areas in this order, so later areas see what earlier ones propose to remove. Read only the selected
areas' references.

| Area | Reference | Read when |
| --- | --- | --- |
| MCP surface | [`references/mcp-surface.md`](references/mcp-surface.md) | before enumerating tools |
| CLI surface | [`references/cli-surface.md`](references/cli-surface.md) | before enumerating commands |
| Cleanup | [`references/cleanup.md`](references/cleanup.md) | before its find step |
| Performance | [`references/performance.md`](references/performance.md) | before the first timed run |
| Tests | [`references/tests.md`](references/tests.md) | before running or collecting any test |
| Docs drift | [`references/docs-drift.md`](references/docs-drift.md) | before its find step |
| Docs compress | [`references/docs-compress.md`](references/docs-compress.md) | before its find step |
| Docs split | [`references/docs-split.md`](references/docs-split.md) | before its find step |

Per area:

1. Find: list candidates against the reference's checklist. If the host supports subagents, split the scope into
   path batches, one read-only `scout` subagent per batch; you keep the plan, classification and decisions. If an
   area ran in more than one batch, run one cross-batch finder, a read-only `reviewer` subagent, over every batch's
   findings for what no batch could see: duplicated behavior, overlaps and contradictions across batches. If
   `scout` or `reviewer` is unavailable, stop that delegation and tell the user which one is missing; never substitute
   another subagent type, and find in your own context instead. Give each finder:
   - the absolute repository path, its batch paths (or, for the cross-batch finder, every batch's findings), the
     step 2 answers and the step 3 intake record, and any baseline output the reference gives finders;
   - the absolute path of the area's reference, to read before searching;
   - the Constraints section, except its install clause, and section 3's finding format, copied in;
   - read-only work: edit, stage, stash or switch nothing, install nothing (report a missing tool as a coverage gap),
     run no tests or timed measurements, and ask the user nothing; you run tests and measurements serially and pass
     their output;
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

- `P1`: a real bug, security or data-loss risk, a measured performance cost, a test that proves nothing, drift that
  misleads a person or agent acting on it, or tool or command overlap that misleads a caller choosing between them.
- `P2`: maintenance cost with a clear payoff (duplicated or dead code, slow tests, derivable guidance, bloated docs).
- `P3`: a nitpick (renames for taste, rewording, reordering). Count it in the coverage; do not present it.

Drop a candidate without named evidence and cost, and count it; AI origin and line count are never findings, while a
cleanup pattern with a location and a named cost is. Leave out what the configured formatter or linter enforces.
Before proposing a follow-up, search open feedback, proposals and issues and reuse a match; otherwise record the
proposed destination in the report and create no feedback file, issue or other item during the run.

On a repeat run, read the previous report's decisions first:

- Present a `Keep` finding again only when its evidence changed; otherwise count it as kept.
- Present a finding left pending again.
- Recheck a finding decided as a change against its evidence; if it still holds, present it as a new finding.

## 4. Decision round

Present every finding of the run in one message, `P1` first, numbered across areas, and wait. A reference that
defines a table presents its area's findings as rows of that table, numbered in the same sequence.

```
**<n>. [P1|P2] <area>: <finding> (`file:line`)**
Recommendation: <disposition>. <one or two lines why; for a change, the edited paths>
```

Compare options only for a real trade-off. Record each decision with its reason and provenance (who decided, when,
on which message):

| Disposition | Record |
| --- | --- |
| Change, behavior preserved | The preservation evidence its reference requires. |
| Behavior change or fix | Its regression evidence, naming each changed behavior. |
| Contract change | The inputs, outputs or callers no longer accepted. |
| Defer | Reason, restart condition and a follow-up destination: a matching open item, or a proposed new one that the run does not create. |
| Keep | The reason the cost is accepted. |

- Leave an unanswered finding pending with nothing applied.
- A decision records the user's intent for that finding (goal, scope and non-goals); it is no approval to integrate
  anything.
- If the run is an exercise (a fixture repository or simulated user), label its decisions as simulated.

## 5. Exit

End the run when every verified finding has a recorded decision or stays pending and the report is written. Apply no
change and prescribe no way to apply one: how agreed findings are applied is the caller's choice, and the report
carries each finding's evidence requirements for whoever applies it.

## 6. Report and completion

Recheck HEAD and dirty paths; if either moved since intake, mark the findings whose cited paths changed as needing
revalidation. Then write the report as a local Markdown file at the intake's destination:

- Intake: run ID, repository identity, revision, dirty state, areas and scope.
- Coverage per area: roots reviewed, excluded with reason, gaps, dropped candidates and `P3` counts.
- Findings with priority, decision, provenance and evidence requirements; follow-ups; counts per disposition and
  pending.
- Outcome: `stopped at decision round` (no answer), `decided` (every finding decided) or `partially decided`.

Open the report with the verified counts (`P1: 0, P2: 4`); zero `P1` means no further sweep is needed, not that
pending decisions are done, and chasing `P2` to zero invites over-cleanup. Claim an area complete only with no pending
decision; name the coverage and gaps of a zero-finding area, and never claim more than the swept scope.

Completion: the report file exists at the intake's destination, its outcome line matches the recorded decisions, and
`git status --short` differs from the intake's dirty set by nothing but the report file.
