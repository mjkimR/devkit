---
id: SPEC-remove-overall-refactor
title: Remove the overall-refactor task kind and widen moonshot returns
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-remove-overall-refactor] remove-overall-refactor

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
   supersession, not body edits); repair citations.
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


## 2. User Stories

- **US-1**: As a developer/agent, I want to implement remove-overall-refactor so that system capabilities are extended.

## 3. Non-Goals

1. **No new workflow or task kind** replaces the removed one.
2. **No rewrite of review-refactor's criteria, report or contract-removal sections** beyond reference repairs.
3. **History stays**: completed specs, `docs/materials/`, envelopes, feedback records and superseded ADR bodies keep
   their text.
4. **No unrelated cleanup**.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
