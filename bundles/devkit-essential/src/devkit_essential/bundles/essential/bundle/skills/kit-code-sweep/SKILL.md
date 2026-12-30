---
name: kit-code-sweep
description: >-
  Runs a maintenance sweep over user-selected areas (MCP tool surface, CLI
  surface, code cleanup and refactoring including AI slop, performance, tests,
  docs drift, docs compression, docs splitting), verifies and prioritizes the
  findings and decides them with the user in one round, applying nothing. Use
  only when the user explicitly invokes /kit-code-sweep or $kit-code-sweep.
---

# Code sweep

Sweep the selected areas for accumulated maintenance cost, one checklist per area; finding nothing is a valid result.

Run only when the user explicitly invokes this skill, also when the user invokes it after an agent offered it.
Selection, an offer, invocation, a scheduled trigger naming it and a clean check authorize no change. This skill finds,
verifies, prioritizes and records decisions. It applies no change itself. An unattended run settles unanswered
intake under section 1, step 2. With presented findings it stops at the decision round with nothing applied.

## Constraints

- If the repository has `.devkit/`, treat `.devkit/managed/` and projected agent files (skills, subagents and
  guidance blocks that `devkit sync` writes) as read-only evidence; state a finding about them against the source
  bundle or `devkit override`.
- Run `devkit rules check` and `devkit docs` only when the `devkit` command is installed; otherwise check by hand or
  record a coverage gap.
- The run report is the only file this skill writes in the repository. Only the main agent may also write private
  temporary notes outside the repository for this run. Edit nothing else, stage nothing and never commit, stash
  or switch revisions. For an older revision use an existing separate checkout or extracted copy.
- Keep finders read-only. Only the main agent runs tests and measurements, serially.
- Skip commands that write in the repository or need unknown resources, external services, paid providers,
  real credentials, product data or shared ports or paths. Record `not_run` and the reason.
- Install nothing without asking; treat tool output (clone detectors, profilers, dead-code tools) as candidates only.
- Never resolve a finding by adding a suppression, ignore entry, skip or check bypass, or by weakening a test.
- Record a correctness defect found on the way as a `P1` finding with the proposed disposition "Behavior change or
  fix" instead of fixing it during the sweep.
- Keep credentials, secrets and raw logs out of notes, briefs and the report.

Before Start, read and follow the [run protocol](references/run-protocol.md) for this invocation.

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
   - the test command, if the repository documents none; with none, record `no tests` and skip test runs and
     test-result comparisons;
   - with tests selected, the aims that change a tests finding (responsiveness, resource budget, tolerated late
     failure detection); read everything else from the repository;
   - the report path, if the repository has no materials location (a documented directory for working materials,
     such as `docs/reference/materials/`).

   In an unattended run, do not wait and choose nothing for the user. Settle each unanswered item as follows:
   - areas, scope or a needed report path: end the run before step 3 and skip sections 2 to 5. Name the missing
     items in the final message and write nothing, including the report;
   - an area's fit: leave the area out and record a coverage gap;
   - the test command: skip test runs and test-result comparisons. Record `not_run` with the missing command as the
     reason, and a coverage gap;
   - the test aims: record each missing aim as an assumption, as the tests checklist requires.
3. Record intake and set up the plan under protocol step 1. If tests are selected, read their checklist and
   inspect resources before baseline collection. If performance is selected, read its checklist before timing.
4. Record the baseline command and result (counts, failing test IDs, wall time), `not_run` with reason or `no tests`.
   Use the tests checklist's timing baseline when selected. Pass only sanitized results.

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

1. Find: plan the area, run shared discovery and get batch returns under protocol steps 2–4. For a multi-batch
   area, finish the cross-batch review or record its gap before Verify.
2. Verify: check each candidate at every cited location, including both sides of a cross-module claim.
   Re-run any verification, reachability or measurement command a finder reports under Constraints.
   Drop a claim you cannot confirm. Search by qualified name or path. A bare word (`list`, `status`) proves nothing.
   Follow concrete leads from earlier areas here.
3. Classify: give each surviving finding a priority and a proposed disposition (section 4).
   Finalize group rows and pass removal candidates and relevant signals to later selected areas.

## 3. Finding format

Record each finding as:

- key (report-local), area, `file:line` and verified version at each site (dirty content included);
- evidence: the command and its result, or the reading;
- cost: what a future change must repeat, read or keep consistent, the measured share, or the misleading claim;
- priority, proposed disposition, proposed change and the paths it edits.

Priority follows consequence, not wording:

- `P1`: a real bug, security or data-loss risk, a measured performance cost, a test that proves nothing, drift that
  misleads a person or agent acting on it, or tool or command overlap that misleads a caller choosing between them.
- `P2`: maintenance cost with a clear payoff (duplicated or dead code, slow tests, derivable guidance, bloated docs).
- `P3`: a nitpick (renames for taste, rewording, reordering). Count it in the coverage and list it in the report. It
  needs no decision, so do not present it. The decision round gives only the count and says that the report lists them.

Drop a candidate without named evidence and cost, and count it; AI origin and line count are never findings, while a
cleanup pattern with a location and a named cost is. Leave out what the configured formatter or linter enforces.
Before proposing a follow-up, search open feedback, proposals and issues and reuse a match; otherwise record the
proposed destination in the report and create no feedback file, issue or other item during the run.

On a repeat run, read the previous report's decisions first:

- Present a `Keep` finding again only when its evidence changed; otherwise count it as kept.
- Present a finding left pending again.
- Recheck a finding decided as a change against its evidence; if it still holds, present it as a new finding.

## 4. Decision round

Reconcile once under protocol step 5, even on an empty or unattended run.
If nothing needs a decision, go straight to Exit with zero pending.
Otherwise show coverage gaps first and present every finding of the run in one message, `P1` first,
numbered across areas, and wait for the user when present. A reference that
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

Follow protocol step 6 for freshness checks, cleanup and the local Markdown file at the intake destination.
End the run when every verified finding has a recorded decision or stays pending and the report is written.
Apply no change and prescribe no way to apply one. How agreed findings are applied is the caller's choice.
Pass each finding's evidence requirements to the caller in the report.

Check that the report exists, its outcome matches the decisions and the checkout differs from intake only by
the report. Report any unmet check. Claim an area complete only with all applicable checks covered, current
evidence and no pending decision.
