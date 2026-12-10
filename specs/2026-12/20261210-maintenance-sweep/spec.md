---
id: SPEC-maintenance-sweep
title: Consolidate maintenance playbooks into a checklist sweep
summary: Replace the five procedure-heavy maintenance playbooks with one checklist-driven sweep playbook (refactor, performance, tests, docs drift), delete weekly-report, and apply findings through the repository's own development workflow.
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DIST-content-packages
  - CAP-DIST-context-and-playbooks
  - CAP-HARN-agent-guidance
related_usecases:
  - UC-keep-the-living-spec-consistent
workflow: sdd-spec-feature
---

# [SPEC-maintenance-sweep] Consolidate maintenance playbooks into a checklist sweep

## 1. Problem Statement & Motivation

The opt-in `maintenance` catalog bundle ships five playbooks (`drift-reconciliation`, `weekly-report`,
`review-refactor`, `performance-pass`, `test-management`), about 70 KB of text. Much of it is procedure the
repository's own development workflow already owns: branching, subagent edits, commits, review loops, work-item
reports and integration, with `performance-pass` reading `review-refactor`'s application sections by heading. Each
playbook also repeats the same invocation gate, unattended stop and decision-round table. An agent running a
maintenance pass loads several kilobytes of procedure before the first judgment criterion, and a change to the shared
parts must be repeated in five places. `weekly-report` couples the bundle to publication outcomes the user no longer
wants.

The user decided to consolidate the bundle into one checklist-driven `sweep` playbook, a router `SKILL.md` with one
checklist reference per area, whose agreed findings go through the repository's normal development workflow.

## 2. User Stories

- **US-1**: As a developer, I want one maintenance sweep over the areas I select (refactor, performance, tests, docs
  drift) so that the agent finds, verifies and prioritizes findings by checklist and asks me once.
- **US-2**: As an AI coding agent running the sweep, I want the shared gate, finding format and decision round stated
  once and each area's judgment criteria in its own reference, so that I load only what the selected areas need.
- **US-3**: As the bundle's maintainer, I want application to defer to the repository's development workflow so that
  no playbook restates branching, review or integration procedure.

## 3. Non-Goals

1. **Scope Excluded**: no area beyond the four the user named (no CLI or MCP surface area, docs compression or
   split); the refactor checklist keeps its existing code, guidance and CLI review questions.
2. **Scope Excluded**: no alias or shim from the removed playbook IDs to `sweep`, and no replacement for
   `weekly-report`.
3. **Scope Excluded**: completed specs (`specs/**`) and materials (`docs/materials/**`) keep their text.
4. **Scope Excluded**: no change to the `devkit playbook` commands, the intake playbook offer or the bundle name, and
   no manual bundle version change; bundle versions move only at release.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The bundle ships one sweep playbook
- **Given** the `maintenance` bundle source
- **When** it is loaded and selected with its default preset `all`
- **Then** it declares exactly one asset, `sweep` (kind `playbook`, source `playbooks/sweep`), and no named preset;
  sync deploys exactly `bundle.toml`, `playbooks/sweep/SKILL.md` and `references/refactor.md`, `performance.md`,
  `tests.md` and `docs-drift.md`; `devkit playbook get maintenance/sweep` returns it and a lexical search for
  "sweep" finds it; no file of `weekly-report`, `drift-reconciliation`, `review-refactor`, `performance-pass` or
  `test-management` remains in the bundle source

### [AC-02] The router states the shared parts once
- **Given** `playbooks/sweep/SKILL.md` and its references
- **When** they are read
- **Then** `SKILL.md` holds the entry gate (it runs only when the user invoked or confirmed it; invocation, a
  scheduled trigger or a clean check authorizes no change; an unattended run stops at the decision round with nothing
  applied), the area run order, a routing table naming each reference, the finding format with priorities `P1`, `P2`
  and `P3`, and the decision-round disposition table; no reference repeats the entry gate, the unattended stop or the
  disposition table

### [AC-03] Agreed findings go through the development workflow
- **Given** the sweep playbook
- **When** a decision round approves findings
- **Then** `SKILL.md` routes each agreed finding through the repository's normal development workflow (`/spec` when
  the spec bundle is installed) in one directive, and no file of the playbook holds a branching, subagent-edit,
  review-loop, work-item report or integration procedure

### [AC-04] The refactor checklist keeps the review criteria
- **Given** `references/refactor.md`
- **When** it is read
- **Then** it lists the code, guidance and CLI review questions, the consolidation rules, the four reduction grounds
  and the behavior-preservation evidence (reachability, call-site options, verification before and after, a
  differential comparison run from an extracted copy rather than a stash)

### [AC-05] The performance checklist keeps the measurement protocol
- **Given** `references/performance.md`
- **When** it is read
- **Then** it states the measurement protocol (timing from outside, a discarded warm-up, at least five interleaved
  repetitions, exit-code and output checks, a noise floor, old and new in one session with the old code from an
  extracted copy), the attribution traps, the behavior-preserving versus contract-change classification and the
  differential inputs a speedup's evidence covers

### [AC-06] The tests checklist keeps the assessment criteria
- **Given** `references/tests.md`
- **When** it is read
- **Then** it keeps native required checks and affected-selection fallbacks, requires inspecting collection hooks and
  resource prerequisites before running tests, keeps required commands synchronous unless independently runnable
  groups cover them, keeps worker checks native and synchronous with the Host's asynchronous lifecycle out of worker
  payloads, requires comparable measurements before a speedup claim and holds the pytest items as a conditional
  section

### [AC-07] The docs-drift checklist works without spec
- **Given** `references/docs-drift.md`
- **When** it is read
- **Then** its general items (documented commands, options, interfaces and behavior against code, tests and
  guidance, with the user deciding which side is intended) need no devkit bundle, and its `devkit docs resolve`,
  `devkit docs refs`, `devkit docs evidence` and `[planned]` items apply only when the docs or spec bundles are
  installed; it reads a planned rule as direction, reports one the implementation already shows as a stale marker and
  reads a rule without a collected test as neither a mismatch nor a coverage gap

### [AC-08] The playbook is compact and self-contained
- **Given** the playbook directory
- **When** its files are measured and scanned
- **Then** its five files total at most 25600 bytes, each is at most 12288 bytes, none cites a repository document
  ID, `SKILL.md` links every reference with a read condition and no reference names another reference

### [AC-09] Spec guidance offers the sweep
- **Given** the spec bundle's milestone-completion and classification references
- **When** they are read
- **Then** milestone completion offers the playbook `devkit playbook get maintenance/sweep` finds, for its docs drift
  area, instead of `maintenance/drift-reconciliation`, and classification names the sweep's decision round instead of
  review-refactor

### [AC-10] The Living Spec describes one sweep
- **Given** `docs/`
- **When** `uv run devkit rules check` runs
- **Then** it reports no error; CAP-DLV-maintenance-sweep and UC-run-a-maintenance-sweep are `active`; the five
  capabilities of the removed playbooks and their six use cases are `status: retired` under `docs/_archive/`;
  ADR-maintenance-sweep supersedes `ADR-review-refactor-application` and `ADR-performance-pass` wholly (both
  `status: superseded`) and the weekly report clauses of `ADR-mcp-runtime-and-shared-artifacts` in part; and no
  active document, package README or guide names a removed playbook as current

## 5. Assumptions

1. The asset ID is `sweep` in the existing `maintenance` bundle (`devkit playbook get maintenance/sweep`), as the
   user's decision names `playbooks/sweep/SKILL.md`.
2. The sweep ends at the decision round and routes approved findings; it has no `apply` mode, because the
   repository's workflow applies them.
3. The scheduling examples of test-management's execution reference (active Host, cloud PR, `devkit exec`) are
   dropped as procedure; their judgment criteria (independent groups, worker ownership, exact-revision evidence) stay
   as checklist items.
4. The refactor checklist keeps the CLI review questions, because `review-refactor` covered the CLI surface.
5. A project that selected a removed preset (`maintenance:upkeep` and the others) gets the existing
   `SELECTION_INVALID` refusal naming `all`; the ADR records this consequence.
6. The three `CAP-DLV-test-management#observation` contract marks on the `devkit exec` lifecycle tests are removed:
   those tests verify `CAP-HARN-isolated-execution`, whose rules carry no rule IDs.
