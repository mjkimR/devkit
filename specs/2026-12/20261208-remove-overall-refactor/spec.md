---
id: SPEC-remove-overall-refactor
title: Remove the overall-refactor task kind and widen moonshot returns
summary: Remove the overall-refactor task kind and its direct-only workflow so multi-area behavior-preserving changes take the ordinary spec path with waves, compress review-refactor's application procedure to the repository workflow, and let moonshot return open ideas beside at least one complete design.
status: in-progress
created: 2026-12-08
related_capabilities:
  - CAP-DLV-delivery-workflows
  - CAP-HARN-agent-guidance
  - CAP-DLV-review-refactor
  - CAP-DLV-performance-pass
  - CAP-DIST-content-packages
  - CAP-DIST-agent-projections
  - CAP-DLV-proposal-planning
related_usecases:
  - UC-route-development-intent
  - UC-review-and-refactor-accumulated-slop
workflow: sdd-spec-feature
---
# [SPEC-remove-overall-refactor] Remove the overall-refactor task kind and widen moonshot returns

## 1. Problem Statement & Motivation

The `spec` bundle carries a fourth task kind, `overall-refactor`, with its own direct-only workflow
`sdd-overall-refactor` (no Unit, no spec bundle). It existed because a spec Unit used to run one worker per Unit,
which could not carry a behavior-preserving change across many areas at once. Development now runs waves of
concurrent leaves inside one Unit (`spec-orchestrate`, Waves within one activity), and repository-wide work such as
SPEC-remove-mcp and SPEC-code-cleanup ran on the spec path. The extra task kind is now a second route for the same
work: it adds classification branches, a workflow, Living Spec rules and playbook routing to maintain.

Agreed intent (user): remove the `overall-refactor` task kind and the `sdd-overall-refactor` workflow; multi-area
refactors take the spec path. Also, in the same unit, let `moonshot` return open ideas beyond one design (decision 6).

### Decisions (Do not re-ask; decided by: user)

1. **Remove** the task kind `overall-refactor` and the workflow `sdd-overall-refactor` everywhere live: the workflow
   source and its `bundle.toml` registration, classification and `spec` skill task-kind tables, `spec-next`
   workflow signals, the managed `AGENTS.md` block template, tests that pin them, and every tracked output
   `devkit sync` regenerates. No shim or alias for the removed kind.
2. **Routing**: a behavior-preserving change across several areas is classified by the ordinary criteria (task kind
   feature or bugfix, planning depth as usual; a multi-area refactor is normally spec depth with waves).
3. **Living Spec**: update `CAP-DLV-delivery-workflows` (task-kind and workflow rules and table),
   `UC-route-development-intent` (alternative 3d and its scenario), `CAP-HARN-agent-guidance` (workflow list),
   `CAP-DLV-review-refactor` and `CAP-DLV-performance-pass` (routing text), retiring rule IDs per the document model;
   record the reversal in a new ADR superseding in part `ADR-delivery-classification` (its overall-refactor
   task kind and workflow, formerly the separate overall-refactor workflow decision) and the routing statements of the
   review-refactor application decision, via
   supersession, not body edits; repair citations.
4. **review-refactor playbook** (`devkit-catalog` maintenance bundle; the owner uses it only in this repository):
   in `references/applying.md`, replace the single-module test and the two-way route (§1 steps 2–4) with "route each
   work item through the repository's development workflow, classified by that workflow's own criteria", drop the
   `overall-refactor` integration wording of §7, and compress the execution procedure §2–§5 (branch, subagent
   edits, commits and verification, review) to a few lines: follow the repository's development workflow; without
   one, apply the work item on its own branch, verify and commit each change separately with its preservation
   evidence, and have the final diff reviewed before integration. Keep the safety points that are not stated
   elsewhere (never discard the user's uncommitted changes; no suppression or check bypass to make a change pass;
   recheck what an agreed removal left unreachable). Keep §6, §8 and `criteria.md` unchanged in substance; update
   the playbook's `SKILL.md` only where it points into the removed sections.
5. **performance-pass playbook**: drop the overall-refactor mentions in `references/changes.md` with equivalent
   routing text; nothing else changes.

6. **Moonshot returns a design plus open ideas** (folded into this unit as a small adjacent wording change): the
   `moonshot` contract (`docs` bundle `subagents/moonshot.md`) asks for at least one complete alternative design and
   any further alternatives, variants or loose ideas worth raising, with no upper limit, each with its assumptions;
   update `CAP-DIST-agent-projections#moonshot-subagent`, `CAP-DLV-proposal-planning#moonshot-brief` and
   `#divergence-routing` and the `spec` bundle's Planning reference so divergences are classified per design and per
   idea; record it in the new ADR (or a second one) superseding in part the "one alternative" statement of the
   brief-only moonshot decision.


### Assumptions

Inferences inside the agreed scope (recorded, not asked):

1. **Cited headings stay.** `performance-pass` cites the `review-refactor` `references/applying.md` headings "Work
   items and route", "Branch and edit tasks", "Subagent edits", "Commits and verification", "Review", "Report",
   "Integration" and "Contract removals" by text, and a `devkit-catalog` bundle test enforces it. Decision 5 keeps
   `performance-pass` otherwise unchanged, so the compressed §2–§5 keep their headings, each with one or two lines.
2. **Restating documents follow.** `ARCH-04-delivery-strategy`, `UC-review-and-refactor-accumulated-slop` and
   `CAP-DIST-content-packages` restate the removed task kind or the direct-mode application procedure; they get the
   matching edits as recorded scope extensions, as do the rules of `CAP-DLV-review-refactor` that describe the
   compressed procedure (Decision 3 names the document, Decision 4 sets the procedure).
3. **Two ADRs.** The task-kind removal and the moonshot return are separate decisions, so each gets its own ADR
   (ADR-remove-overall-refactor and ADR-moonshot-design-plus-ideas); `ADR-performance-pass` is superseded in part too,
   because its statement that the overall-refactor route is granted to `review-refactor` runs only loses its object.
4. **No code change.** The proposal and spec code already accepts only `feature` and `bugfix` as task kinds
   (`TASK_KINDS`), so the removal touches bundle text, workflow registration, tests and documents only.

## 2. User Stories

- **US-1**: As a developer or agent classifying a behavior-preserving change that spans several areas, I want it
  classified by the ordinary task-kind and depth criteria, so that one route (normally `spec` depth with waves)
  serves all refactors and no second task kind and workflow must be maintained (`UC-route-development-intent`).
- **US-2**: As a user of the `review-refactor` playbook, I want each agreed work item routed through the
  repository's development workflow by that workflow's own criteria, with the execution procedure reduced to the
  safety points not stated elsewhere, so that the playbook carries no second refactor route
  (`UC-review-and-refactor-accumulated-slop`).
- **US-3**: As the Planning runner, I want `moonshot` to return at least one complete alternative design plus any
  further alternatives, variants or loose ideas, each with its assumptions, so that divergences are classified per
  design and per idea and no promising idea is cut by a count limit.

## 3. Non-Goals

1. **No new workflow or task kind** replaces the removed one.
2. **No rewrite of review-refactor's criteria, report or contract-removal sections** beyond reference repairs.
3. **History stays**: completed specs, `docs/materials/`, envelopes, feedback records and superseded ADR bodies keep
   their text.
4. **No unrelated cleanup**.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The workflow is no longer shipped
- **Given** the `spec` bundle after the change, synced into this repository
- **When** `uv run devkit workflow show sdd-overall-refactor` runs
- **Then** it exits `2` with `WORKFLOW_NOT_FOUND`, whose discovered ids are exactly `sdd-proposal`,
  `sdd-session-bugfix`, `sdd-session-feature`, `sdd-spec-bugfix` and `sdd-spec-feature`; `bundle.toml` declares no
  `sdd-overall-refactor` asset and no preset lists it; and `uv run devkit sync --check` exits `0`

### [AC-02] No live bundle text names the removed task kind
- **Given** the bundle sources of `devkit-spec`, `devkit-docs` and `devkit-catalog` after the change
- **When** they are searched for `overall-refactor`, `overall refactor` and `sdd-overall-refactor`
- **Then** no file matches, and a `devkit-spec` integration test that scans every `spec` bundle source fails if one
  reappears

### [AC-03] Classification has two task kinds
- **Given** the `spec` constitution (`AGENTS.md.jinja`), the `spec` skill's start table and `references/classification.md`
- **When** an agent classifies a behavior-preserving change across several areas
- **Then** the texts name only `feature` and `bugfix` as task kinds, state that such a change is classified by the
  ordinary criteria (normally `spec` depth with waves), and the `spec-next` workflow signals name only the two
  session workflows as unit-less

### [AC-04] review-refactor routes through the repository workflow
- **Given** the `review-refactor` playbook's `references/applying.md`
- **When** a decision round agrees changes
- **Then** §1 routes each work item through the repository's development workflow classified by that workflow's own
  criteria, with no single-module test and no two-way route; §2–§5 keep their headings with at most a few lines in
  total (follow the repository workflow; without one, apply on the work item's own branch, verify and commit each
  change separately with its preservation evidence, review the final diff before integration); the three safety
  points (never discard the user's uncommitted changes; no suppression, exception or check bypass to make a change
  pass; recheck what an agreed removal left unreachable) remain; §7 names no task kind; §6, §8 and `criteria.md` are
  unchanged in substance; and the existing heading-citation test of `performance-pass` passes

### [AC-05] performance-pass keeps its route without the removed kind
- **Given** the `performance-pass` playbook's `references/changes.md`
- **When** its override 3 is read
- **Then** it states that the work item's branch and integration path are those of the workflow the decision round
  routed it to, names no overall-refactor workflow or task kind, and no other part of the playbook changes

### [AC-06] The Living Spec states one refactor route
- **Given** `CAP-DLV-delivery-workflows`, `UC-route-development-intent`, `CAP-HARN-agent-guidance`,
  `CAP-DLV-review-refactor`, `CAP-DLV-performance-pass`, `ARCH-04-delivery-strategy`,
  `UC-review-and-refactor-accumulated-slop` and `CAP-DIST-content-packages`
- **When** they are read after the change
- **Then** none names `overall-refactor` or `sdd-overall-refactor` as live; the workflow catalog and stage list have
  five workflows; alternative 3d and its scenario are gone; `CAP-DLV-review-refactor` states the repository-workflow
  route and the compressed application rules; retired rule IDs have no inbound citation; and
  `uv run devkit rules check --ci --base 7336943f8` exits `0`

### [AC-07] The reversals are recorded by supersession
- **Given** the decision records after the change
- **When** `docs/decisions/` is read
- **Then** one new accepted ADR records the task-kind removal with `supersedes` naming `ADR-delivery-classification`,
  `ADR-review-refactor-application` and `ADR-performance-pass`; one new accepted ADR records the widened moonshot
  return with `supersedes` naming `ADR-brief-only-moonshot-subagent`; each superseded ADR stays `accepted` and its
  diff adds only one "Superseded in part by" line per superseder

### [AC-08] moonshot returns a design plus open ideas
- **Given** the `docs` bundle's `subagents/moonshot.md` and its projections
- **When** the contract is read or synced
- **Then** it asks for at least one complete alternative design and any further alternatives, variants or loose
  ideas worth raising, with no upper limit, each with its assumptions; its description says so; the brief-only,
  read-nothing and modify-nothing rules are unchanged; and `test_moonshot_subagent.py` asserts the new return

### [AC-09] Divergences are classified per design and per idea
- **Given** the `spec` skill's `references/planning.md`, `CAP-DLV-proposal-planning#moonshot-brief`,
  `CAP-DLV-proposal-planning#divergence-routing` and `CAP-DIST-agent-projections#moonshot-subagent`
- **When** a Planning runner folds a `moonshot` return
- **Then** the texts direct it to classify and route each divergence of every returned design and every idea by the
  existing classes, the material's count line counts across all of them, and the brief stays unchanged

### [AC-10] Shared outputs are regenerated and checks pass
- **Given** the final head of the unit
- **When** `just lint-check`, `just check`, `uv run devkit generated check`, `uv run devkit sync --check`,
  `uv run devkit rules check --ci --base 7336943f8` and `just test-affected --base 7336943f8` run in the worktree
- **Then** each exits `0`, and every tracked file `devkit sync` wrote is committed
