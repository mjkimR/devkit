---
id: CAP-DLV-maintenance-sweep
title: Code Sweep
summary: "The explicitly invoked kit-code-sweep skill reconciles checklist coverage across selected areas before one decision round. Its report separates remaining gaps from decisions and leaves application to the caller."
area: delivery
status: active
usecases:
  - UC-run-a-maintenance-sweep
entrypoints:
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-code-sweep/SKILL.md
created_at: 2026-12-10
---

# [CAP-DLV-maintenance-sweep] Code Sweep

## 1. Summary

The opt-in `skills` preset of the `essential` bundle supplies one directory-form skill, `kit-code-sweep`
(`CAP-DIST-essential-bundle`): `SKILL.md` is a router holding the entry gate, the area run order, the finding format,
the single decision round and the exit condition. The required `references/run-protocol.md` governs planning,
cross-batch review, reconciliation and reporting (`ADR-code-sweep-coverage`). Each area has one checklist.
Only the user's explicit `/kit-code-sweep` invocation runs it. The skill finds, verifies,
prioritizes and decides; applying agreed findings, branching, review and integration belong to the caller, and the
skill names no workflow for them (`ADR-essential-delegation-package`, `ADR-maintenance-sweep`). It complements
per-feature `spec-sync` with periodic drift review. Agents use settled intent to recommend a correction.
The user decides what to do with the finding (`ADR-reconcile-settled-intent`). Rules that bind an agent or a skill step are checked by
review only unless they name a check.

Scope: all
Applies: global/intent/documentation-drift

## 2. Scope & Boundary

- **In-Scope**: checklist review of user-selected roots for the MCP tool surface, the command-line surface, cleanup,
  measured performance cost, test-suite arrangement and documentation drift, compression and splitting; verification
  at each cited location, private planning, cross-batch review, coverage reconciliation, priorities, one decision
  round and a local run report.
- **Out-of-Scope**: applying changes, branching, review and integration (the caller); a scheduler, trigger or run
  history; weekly progress reports and their publication; projecting and selecting the skill
  (`CAP-DIST-essential-bundle`); user-global installation (`SPEC-dist-global-scope`); executor runtime semantics
  (`CAP-HARN-isolated-execution`); rule adoption (`CAP-GOV-rule-authoring`).

## 3. Business Rules & Policies

1. **One code-sweep skill**: The `essential` bundle's `skills` preset MUST ship one directory-form `kit-code-sweep` skill
   whose `SKILL.md` requires `references/run-protocol.md` before Start and routes to one checklist per area in
   this order, `mcp-surface`, `cli-surface`, `cleanup`, `performance`,
   `tests`, `docs-drift`, `docs-compress` and `docs-split`.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
2. **Entry**: The skill MUST run only when the user invoked it, also after an agent's offer, and selection, an offer,
   invocation or a clean check MUST NOT authorize a change; WHEN no user answers presented findings, the run MUST stop
   at the decision round with nothing applied. WHEN no user answers intake, the run MUST choose nothing for the user: it
   MUST end before planning, name the missing items and write nothing if the areas, scope or a needed report path is
   unanswered, and otherwise MUST leave out an area whose fit is unanswered as a coverage gap, record an unanswered test
   command as `not_run` with a coverage gap and record each unanswered test aim as an assumption.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
3. **Verified findings**: WHEN preparing a finding for decision, the main agent MUST verify every cited location
   including both sides of a cross-module claim, rerun any finder-reported verification, reachability or measurement
   command, record evidence and named cost and drop and count any claim it cannot confirm.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
4. **Priorities**: Each finding MUST carry `P1` (bug, safety or data-loss risk, measured cost, a test that proves
   nothing, misleading drift), `P2` (maintenance cost with a clear payoff) or `P3` (nitpick). The report MUST count the
   `P3` findings and list each one once with its area, location, observation and smallest fix. The decision round MUST
   give only their count and MUST NOT ask for a decision on them; the outcome and the pending count ignore them.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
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
8. **Docs drift without spec**: The docs drift checklist MUST apply in a repository without the docs or development bundles;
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
12. **Exit without application**: The skill MUST end when all verified findings are decided or pending and
    the report is written, limit writes to that report and private temporary notes outside the repository,
    apply nothing and leave application entirely to the caller without prescribing a mode, applier or workflow.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
13. **Temporary plan**: WHEN safe temporary storage is available, the main agent MUST create a private
    directory outside the checkout and Git metadata once per run with `mktemp -d`, restrict access to itself
    and attempt cleanup of only its own verified notes and empty directory on exit or a handled stop.
    Notes contain only this run's plan and sanitized evidence. They exclude source copies, credentials,
    secrets and raw logs.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
14. **Inline fallback**: IF safe storage is unavailable, THEN the main agent MUST disclose the fallback,
    keep the same plan inline and mark any lost evidence as a gap.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
15. **Cross-batch evidence**: WHEN an area spans multiple batches, the agent MUST complete one read-only
    comparison before verification or report the missing comparison as a gap.
    Shared probes supply leads alongside findings. For cleanup, docs drift, docs compress, CLI and MCP
    surfaces and tests, each batch supplies a digest of at most eight lines even with no local findings.
    Performance and docs split still require comparison but need no digest. The reviewer reads both
    sources before raising a cross-module candidate. Any omitted scope requires direct inspection or
    a reported comparison gap.
    If the role is unavailable, the main agent reports the fallback and performs the comparison locally
    or records the gap.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
16. **Coverage reconciliation**: WHEN preparing the decision round, even on an unattended or empty run,
    the main agent MUST reconcile assignments, reads, batch results, checklist groups, shared checks, required
    comparisons and evidence freshness against intake once and identify remaining gaps with reasons before decisions.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
17. **Independent coverage**: The agent MUST report coverage separately from decisions and claim an area
    complete only with every applicable check covered, current evidence and no pending decisions.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
18. **Existing owner**: WHEN the cleanup area proposes a consolidation, the finding MUST name an existing owner also outside the selected roots or state
    that none was found, list every caller with a reason for each that stays, and say whether the duplicate was written after its owner.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.

19. **Drift recommendations**: WHEN code and documentation disagree, the agent MUST recommend the correction
    that follows from the applicable decision without reopening it, raising intent in the decision round only
    if it remains unclear which side is wrong or intent would have to change.
    Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
    Entrypoints: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-code-sweep/references/docs-drift.md`

## 4. Interfaces & Data Contracts

- Select with `essential = ["subagents", "skills"]` and run by explicit `/kit-code-sweep` invocation; the default
  selection does not project it. `CAP-DIST-essential-bundle` states the check for a same-name user-global skill to make
  before selecting it. User-global installation is left to an explicit global `devkit add` call of
  `SPEC-dist-global-scope`, never a default.
- Areas: MCP surface, CLI surface, cleanup, performance, tests, docs drift, docs compress and docs split, run in that
  order.
- The only repository write is a local Markdown report under the materials location or at the path the
  user names if none exists. It omits scratch paths, secrets and raw logs. It discloses fallback and cleanup
  issues. Read-only finders receive sanitized summaries inline.
- Intake includes run ID, repository identity, HEAD, dirty state, selected areas, scope and baseline.
  Each area assigns every in-scope path once and reports assigned and read paths by batch, exclusions with
  reasons, shared checks, comparison status and gaps. Unreviewed scope remains a gap.
- Groups follow each checklist’s level-two headings, using their level-three children where present.
  Each group identifies read paths, a probe or the missing check
  and reports `checked N` with verified keys, `clean`,
  `N/A (reason)` or `gap (reason)`. A gap can retain confirmed keys. For post-change proof, the sweep checks
  the evidence requirements attached to a finding. Execution belongs to the caller because no change was applied.
- Recheck changed evidence before presentation or withhold the candidate and mark a gap. At exit compare
  findings and coverage with their presentation versions. Flag stale findings for revalidation and record
  affected coverage as a gap while preserving decisions. Separately check HEAD, dirty paths and dirty content
  against intake. Unexpected changes beyond the report leave the checkout check unmet.
- The report gives verified counts first, counts distinct findings once, keeps dropped and `P3` counts
  separate and omits `P3` keys. It includes findings, evidence, priorities, decisions, provenance, follow-ups,
  required proof, disposition totals and pending count. No answer to presented findings gives
  `stopped at decision round`, some answers give `partially decided` and all answered or none needed gives
  `decided` with zero pending. A report can close an incomplete run.
