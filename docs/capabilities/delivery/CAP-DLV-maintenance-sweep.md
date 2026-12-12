---
id: CAP-DLV-maintenance-sweep
title: Code Sweep
summary: "The explicitly invoked code-sweep skill sweeps user-selected areas (MCP and CLI surfaces, cleanup, performance, tests, docs drift, compression and splitting) by checklist and decides evidenced findings with the user in one round; applying agreed findings is the caller's choice."
area: delivery
status: active
usecases:
  - UC-run-a-maintenance-sweep
entrypoints:
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/SKILL.md
created_at: 2026-12-10
---

# [CAP-DLV-maintenance-sweep] Code Sweep

## 1. Summary

The opt-in `skills` preset of the `essential` bundle supplies one directory-form skill, `code-sweep`
(`CAP-DIST-essential-bundle`): `SKILL.md` is a router holding the entry gate, the area run order, the finding format,
the single decision round, the exit condition and the report, and one reference per area under `references/` holds
that area's checklist. Only the user's explicit `/code-sweep` invocation runs it. The skill finds, verifies,
prioritizes and decides; applying agreed findings, branching, review and integration belong to the caller, and the
skill names no workflow for them (`ADR-essential-delegation-package`, `ADR-maintenance-sweep`). It complements
per-feature `spec-sync` with periodic, user-decided drift review
(`ADR-dual-source-of-truth-and-periodic-reconciliation`). Rules that bind an agent or a skill step are checked by
review only unless they name a check.

## 2. Scope & Boundary

- **In-Scope**: checklist review of user-selected roots for the MCP tool surface, the command-line surface, cleanup,
  measured performance cost, test-suite arrangement and documentation drift, compression and splitting; verification
  of each finding at its location; priorities; one decision round; a local run report.
- **Out-of-Scope**: applying changes, branching, review and integration (the caller); a scheduler, trigger or run
  history; weekly progress reports and their publication; projecting and selecting the skill
  (`CAP-DIST-essential-bundle`); user-global installation (`SPEC-dist-global-scope`); executor runtime semantics
  (`CAP-HARN-isolated-execution`); rule adoption (`CAP-GOV-rule-authoring`).

## 3. Business Rules & Policies

1. **One code-sweep skill**: The `essential` bundle's `skills` preset MUST ship one directory-form `code-sweep` skill
   whose `SKILL.md` routes to one reference per area: `mcp-surface`, `cli-surface`, `cleanup`, `performance`,
   `tests`, `docs-drift`, `docs-compress` and `docs-split`.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
2. **Entry**: The skill MUST run only when the user invoked it, also after an agent's offer, and selection, an offer,
   invocation or a clean check MUST NOT authorize a change; WHEN no user answers the decision round, the run MUST stop
   there with nothing applied.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
3. **Verified findings**: WHEN a candidate enters the decision round, the agent MUST have confirmed it at its cited
   location, re-run any verification, reachability or measurement command a subagent reported, and recorded its
   evidence and named cost; a candidate without them MUST be dropped and counted in the coverage.
4. **Priorities**: Each finding MUST carry `P1` (bug, safety or data-loss risk, measured cost, a test that proves
   nothing, misleading drift), `P2` (maintenance cost with a clear payoff) or `P3` (nitpick); `P3` findings MUST be
   counted and MUST NOT be presented.
5. **One decision round**: The agent MUST present every finding of the run in one decision round, `P1` first, and
   record each decision as change with behavior preserved, behavior change or fix (with its regression evidence,
   naming no work item), contract change, defer (restart condition and a matching open item or a proposed destination the run does not
   create) or keep (reason) with its
   provenance; an unanswered finding MUST stay pending with nothing applied.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
6. **Area checklists**: The cleanup checklist MUST keep the review questions, reduction grounds and preservation
   evidence; the performance checklist MUST keep the unprofiled, interleaved, same-session measurement protocol with
   its noise floor and the behavior-preserving versus contract-change classification; a measured result below the
   noise floor MUST be reported as no measurable change.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
7. **Native test checks**: WHEN the tests area recommends an arrangement, it MUST preserve the consumer's native
   required checks, affected-selection fallbacks and final integrated-result checks, keep required commands
   synchronous unless independently runnable groups cover them, and keep worker checks native and synchronous with
   the Host's asynchronous lifecycle out of worker payloads; devkit, a harness and a spec workflow MUST stay optional.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
8. **Docs drift without spec**: The docs drift checklist MUST apply in a repository without the docs or spec bundles;
   WHERE they are installed, it MUST read a `[planned]` rule or `status: planned` document as direction, report one the
   implementation already shows as a stale marker, and read a rule without a collected test as neither a mismatch nor
   a coverage gap.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
9. **Compact and self-contained**: Each file of the skill MUST stay within the `RULE-skill-document-size` limit and
   MUST cite no document of this repository.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
10. **CLI surface**: WHEN the CLI surface area proposes removing a command, the agent MUST have searched its usage by
    qualified command path and checked every usage evidence class, MUST propose it only for a command rated Low with
    every class clean, MUST present it as a contract change, and MUST ask a separate explicit confirmation for a
    command with no usage data.
    The CLI decision table shows each verified output issue on a retained command in a separate `output` row
    outside the removal funnel. The command keeps its rating. High ratings appear only in the count.
    Rows follow finding priority (`P1` first), then Low first within each priority, then impact.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
11. **Managed files protected**: WHILE the repository has `.devkit/`, the sweep MUST treat `.devkit/managed/` and
    projected agent files as read-only and state a finding about them against the source bundle or `devkit override`.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
12. **Exit without application**: The skill MUST end its run when every verified finding has a recorded decision or
    stays pending and the run report is written, MUST write no file but that report, MUST apply no change itself and
    MUST prescribe no application
    procedure (no apply mode, applier subagent or workflow routing); how agreed findings are applied is the caller's
    choice.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.

## 4. Interfaces & Data Contracts

- Select with `essential = ["subagents", "skills"]` and run by explicit `/code-sweep` invocation; the default
  selection does not project it, and projects are not told to select it before the `SPEC-dispatch-package` cutover
  (`CAP-DIST-essential-bundle`). User-global installation is left to an explicit
  global `devkit add` call of `SPEC-dist-global-scope`, never a default.
- Areas: MCP surface, CLI surface, cleanup, performance, tests, docs drift, docs compress and docs split, run in that
  order.
- The report is an ordinary local Markdown file under the repository's materials location, else a path the user
  names: intake (run ID, repository identity, revision, dirty state, areas, scope), coverage per area, findings with
  priority, decision and provenance, follow-ups, counts, and the outcome `stopped at decision round`, `decided` or
  `partially decided`.
