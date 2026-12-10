---
id: CAP-DLV-maintenance-sweep
title: Maintenance Sweep
summary: "An explicitly invoked or confirmed maintenance playbook sweeps user-selected areas (CLI surface, refactor, performance, tests, docs drift) by checklist, decides evidenced findings with the user in one round and routes agreed findings through the repository's development workflow."
area: delivery
status: active
usecases:
  - UC-run-a-maintenance-sweep
entrypoints:
  - packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/SKILL.md
created_at: 2026-12-10
---

# [CAP-DLV-maintenance-sweep] Maintenance Sweep

## 1. Summary

The opt-in `maintenance` catalog bundle supplies one directory-form playbook, `sweep` (`CAP-DIST-content-packages`):
`SKILL.md` is a router holding the entry gate, the area run order, the finding format, the single decision round and the
report, and `references/cli-surface.md`, `references/refactor.md`, `references/performance.md`, `references/tests.md`
and `references/docs-drift.md` hold one checklist per area. Explicit invocation through `devkit-playbook`, exact
`devkit playbook get maintenance/sweep` or the user's confirmation of a `spec` intake offer loads it on demand
(`CAP-DIST-context-and-playbooks`). The sweep finds and decides; the repository's own development workflow applies
(`ADR-maintenance-sweep`). It complements per-feature `spec-sync` with periodic, user-decided drift review
(`ADR-dual-source-of-truth-and-periodic-reconciliation`). Rules that bind an agent or a playbook step are checked by
review only unless they name a check.

## 2. Scope & Boundary

- **In-Scope**: checklist review of user-selected roots for the command-line surface, refactoring (code, guidance),
  measured performance cost, test-suite arrangement and documentation drift; verification of each finding at its
  location; priorities; one decision round; routing of agreed findings; a local run report.
- **Out-of-Scope**: applying changes, branching, review and integration (the repository's development workflow,
  `CAP-DLV-delivery-workflows` where the spec bundle is installed); a scheduler, trigger or run history; weekly
  progress reports and their publication; executor runtime semantics (`CAP-HARN-isolated-execution`); rule adoption
  (`CAP-GOV-rule-authoring`).

## 3. Business Rules & Policies

1. **One sweep playbook**: The `maintenance` bundle MUST declare exactly one asset, the playbook `sweep`, with no
   named preset; selection with its default `all` MUST deploy `SKILL.md` and its five references.
   Test: `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`.
2. **Entry**: The playbook MUST run only when the user invoked or confirmed it, and selection and retrieval MUST NOT
   execute it; invocation, a scheduled trigger or a clean check MUST NOT authorize a change, and WHEN no user answers
   the decision round, the run MUST stop there with nothing applied.
3. **Verified findings**: WHEN a candidate enters the decision round, the agent MUST have confirmed it at its cited
   location, re-run any verification, reachability or measurement command a subagent reported, and recorded its
   evidence and named cost; a candidate without them MUST be dropped and counted in the coverage.
4. **Priorities**: Each finding MUST carry `P1` (bug, safety or data-loss risk, measured cost, a test that proves
   nothing, misleading drift), `P2` (maintenance cost with a clear payoff) or `P3` (nitpick); `P3` findings MUST be
   counted and MUST NOT be presented.
5. **One decision round**: The agent MUST present every finding of the run in one decision round, `P1` first, and
   record each decision as change with behavior preserved, behavior change or fix (its own work item with regression
   evidence), contract change, defer (destination and restart condition) or keep (reason) with its provenance; an
   unanswered finding MUST stay pending with nothing applied.
6. **Route through the development workflow**: WHEN the user agrees a finding, the agent MUST route it through the
   repository's normal development workflow (`/spec` where the spec bundle is installed); the decision supplies that
   work's intent and MUST NOT supply its integration approval.
7. **Area checklists**: The refactor checklist MUST keep the review questions, reduction grounds and preservation
   evidence; the performance checklist MUST keep the unprofiled, interleaved, same-session measurement protocol with
   its noise floor and the behavior-preserving versus contract-change classification; a measured result below the
   noise floor MUST be reported as no measurable change.
8. **Native test checks**: WHEN the tests area recommends an arrangement, it MUST preserve the consumer's native
   required checks, affected-selection fallbacks and final integrated-result checks, keep required commands
   synchronous unless independently runnable groups cover them, and keep worker checks native and synchronous with
   the Host's asynchronous lifecycle out of worker payloads; devkit, a harness and a spec workflow MUST stay optional.
   Test: `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py`.
9. **Docs drift without spec**: The docs drift checklist MUST apply in a repository without the docs or spec bundles;
   WHERE they are installed, it MUST read a `[planned]` rule or `status: planned` document as direction, report one the
   implementation already shows as a stale marker, and read a rule without a collected test as neither a mismatch nor
   a coverage gap.
10. **Compact and self-contained**: The playbook's files MUST total at most 36864 bytes, each at most 12288 bytes,
    cite no repository document ID, and link every reference from `SKILL.md` with its read condition.
    Test: `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`.
11. **CLI surface**: WHEN the CLI surface area proposes removing a command, the agent MUST have searched its usage by
    qualified command path and checked every usage evidence class, MUST propose it only for a command rated Low with
    every class clean, MUST present it as a contract change, and MUST ask a separate explicit confirmation for a
    command with no usage data.
    Test: `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`.

## 4. Interfaces & Data Contracts

- Select with `devkit add maintenance` (preset `all`); retrieve with `devkit playbook get maintenance/sweep`.
- Areas: CLI surface, refactor (surfaces `code`, `guidance`), performance, tests, docs drift, run in that order.
- The report is an ordinary local Markdown file under the owning unit's materials or the repository's materials
  location: intake (run ID, repository identity, revision, dirty state, areas, scope), coverage per area, findings
  with priority, decision and provenance, follow-ups, counts, and the outcome `stopped at decision round`, `routed` or
  `partially routed`.
