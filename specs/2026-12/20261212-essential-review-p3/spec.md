---
id: SPEC-essential-review-p3
title: Include P3 findings in essential review and triage
summary: Show optional, evidence-backed P3 findings in essential code review and explicit triage. Keep rework limited to P1 and distinguish review convergence from the caller’s remaining choices.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-essential-review-p3] Include P3 findings in essential review and triage

## 1. Problem Statement & Motivation

Handed off from proposal PROP-essential-review-p3 on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-essential-review-p3`
- Target Docs Blueprint: `PROP-essential-review-p3-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A reviewer can show that one reachable expression is hard to read without finding a defect or a maintenance cost.
The two-grade output of the essential reviewer has no place for that observation. Explicit triage also discards it.
Giving the caller a location, evidence and a small fix should let them weigh the suggestion without another fix round.
`MAT-essential-review-p3` records the baseline and alternatives.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Include P3 findings in essential review and triage so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1** — What evidence separates an optional improvement from taste?
- **Q2** — Which triage paths admit P3, and which findings survive a follow-up?
- **Q3** — What does the caller see when review ends with suggestions outstanding?

### 3. Proposed Design & Impact

#### Planning decisions

1. **Q1. Require a concrete local impediment.** Apply existing P1 and P2 criteria first. For P3, identify a
   reachable use at `file:line`, show the exact ambiguity or needless step and suggest a local, low-risk,
   behavior-preserving edit. For example, in a correct timeout conversion next to second-based inputs, rename
   the local `timeout` to `timeout_ms` when its units are visible only at the call site. A wrong unit passed to
   a reachable call is a defect. A preference for `delay` over `timeout` alone gets dropped.
2. **Q2. Grade in both skills.** Carry this filter into explicit triage for supplied findings, direct review and
   delegated review. Visibility across those routes outweighs the smaller edit of changing the reviewer alone.
   Keep each skill self-contained. Check both against the same examples to catch drift.
   Grade each candidate from evidence before applying the re-review filter, regardless of its incoming label.
   Preserve the separate triage P2 correctness and complexity criteria.
3. **Q3. Separate rework from decisions.** Return counts for all three grades even at zero. Show surviving
   suggestions, with P2 ahead of optional P3. Only P1 triggers automatic rework. On a second review, check
   earlier P1 fixes and the changed code for regressions. Do not solicit fresh P3. The caller retains still
   applicable suggestions across rounds, removing duplicates and items invalidated by fixes. Zero P1 ends
   rework even if the caller has yet to choose any suggestions. At the two-round cap report remaining P1
   for decision without claiming convergence or starting a third round.

`ADR-essential-review-p3` records the contract choice. See `target-docs.md` for the rule drafts and report formats.

#### Development checks

Extend the existing asset assertions under `bundles/devkit-essential/tests/integration/bundles/essential/`.
Check each instruction in its own section, including delegated prompts and the final report. Reject stale
two-grade instructions. Walk these examples against the delivered texts during independent review.
Text checks cover the instructions, not model compliance.

| Case | Input | Expected observation |
| --- | --- | --- |
| AC1 | Timeout example, taste rename, unreachable guard, formatter change | Only the evidenced local rename survives. Without it, all counts are zero. |
| AC2 | One defect, one clear maintenance payoff and one P3 | Reviewer returns `P1=1 P2=1 P3=1` in severity order. Only the defect goes to an implementer. A clean fix leaves applicable P2 and P3 visible once. |
| AC3 | A prior defect still open or a regression at round two | The caller gets open P1 with evidence and no third round. |
| AC4 | Explicit triage of duplicate optional findings and a mislabeled reachable defect, or equivalent direct and delegated reviews | Each route yields one P1 and one optional P3. The verifier receives no proposed grade. A P3 alone gives `Summary: P1: 0, P2: 0, P3: 1 — Converged; no further review round needed` and one visible suggestion. |
| AC5 | Triage re-review with one resolved prior P3, one open prior P3, new P2/P3 and a reachable fix-introduced P1 supplied as P3 | The first P3 appears only under resolved, the second remains optional. New P2/P3 are filtered. Counts are 1/0/1 and the verdict requires a P1 fix. Without the regression, counts are 0/0/1 and review converges. |
| AC6 | Verify multiple incomplete cross-file claims about the timeout example and a taste-only rename | The verifier confirms the reachable unit ambiguity with code evidence and refutes the unsupported ambiguity. It assigns no grade. Triage keeps only the former as optional P3. |

Run `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/` and `uv run devkit rules check`
on the changed files. Also run the hygiene phase with `--phase hygiene` for `RULE-skill-document-size`.
Retain the 12,288-byte skill limit, explicit invocation and skill-local references.

#### Scope excluded

No shared stance, generic subagent, delivery workflow, code sweep, config, dependency or feature edge changes.
Only the Routing section changes in `orchestrate/SKILL.md`. Preserve the carried stance byte-for-byte against
the integrated source. Coordinate sequential edits to that file, its tests and the capability with
`PROP-orchestration-reply-style` if they overlap. Either order works. Recheck the stance and size after combining.
The decision directory is limited to the promoted decision's draft references.

### 4. Lifecycle & Retirement Criteria

Planning ends with a reviewed direction and its evidence. The Host owns acceptance, handoff to
`sdd-spec-feature` and any rejection. Development delivers the skill changes, tests and capability updates together.

