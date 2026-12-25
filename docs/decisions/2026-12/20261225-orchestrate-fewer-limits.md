---
id: ADR-orchestrate-fewer-limits
title: Orchestrate recommends where a fixed limit prevents no certain loss
summary: "For orchestrate, we replace or relax its repair, lookup, substitution, comparison and nesting limits, to let the coordinator finish solvable work, accepting that it judges when to stop or skip a check."
status: accepted
created_at: 2026-12-25
proposal: SPEC-orchestrate-fewer-limits
supersedes: [ADR-active-orchestrate-delegation, ADR-leads-on-request, ADR-generic-subagents-in-docs-bundle, ADR-role-worker-subagent, ADR-essential-delegation-package]
---

# [ADR-orchestrate-fewer-limits] Orchestrate recommends where a fixed limit prevents no certain loss

## 1. Context & Problem Statement

`orchestrate` stopped a part after one failed repair, allowed three lookups before the first dispatch, stopped a
delegation when a subagent type was missing and compared the worktree around every batch of readers. Each number or stop
answers a possible waste, but some end work that one more attempt or another subagent would finish.
`ADR-adaptive-host-discretion` set the test for adaptive development: a fixed limit needs a loss that is nearly certain
without it. These limits do not meet it.

## 2. Decision Drivers

- Solvable work gets finished.
- The coordinator spends steps only where they can change something.
- Early, broad delegation stays the behavior the user chose.
- SDD keeps its own limits.

## 3. Considered Options

- **Recommendations with the reason to stop** (selected): work continues while it makes progress, but the coordinator
  has to judge progress.
- **Higher numbers**: easy to check, but any number is wrong for some task.
- **Keep the limits**: predictable cost, but solvable work stops early.

## 4. Decision Outcome

We replace or relax the limits, because a reason to continue or stop fits more tasks than a number.

- A failed check is repaired while the attempts make progress. Then the coordinator, or a lead for its part, changes the
  approach, and it stops with a report when that makes no progress either. → `CAP-DIST-essential-bundle#repair-of-failed-checks` (MUST, SHOULD),
  `CAP-DIST-essential-bundle#lead-dispatch-bounds` (SHOULD)
- The coordinator makes the quick lookups it needs to split the task, without a number. →
  `CAP-DIST-essential-bundle#active-delegation` (MUST)
- A missing subagent is replaced by another available one, and the user learns what changed. →
  `CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate` (MUST),
  `CAP-DIST-essential-bundle#coordinated-product-review` (MUST)
- Writers' actual changes are always checked. The comparison before and after a batch is the default way. Readers need
  none, and a suspected write by a reader is traced from the current state. → `CAP-DIST-essential-bundle#batch-comparison` (MUST, SHOULD)
- Three tiers are the usual depth, and deeper nesting is an exception with a clear benefit. →
  `CAP-DIST-essential-bundle#lead-depth` (SHOULD)
- What the user chose stays: active delegation, reviews and leads only on request, and no modes. One owner per file
  stays because concurrent edits overwrite each other.
- SDD skills cite the stance as their base, and their own sequencing, scope and delegation limits still win. →
  `CAP-HARN-agent-guidance#orchestration-stance-as-base` (MUST)

Supersedes in part `ADR-active-orchestrate-delegation`: the clauses "Readers, and writers on a host without native projection, are compared once per concurrent batch" and "A failed required check of a change gets one repair" as fixed limits only; a repair stays unfinished work and not rework.

Supersedes in part `ADR-leads-on-request`: the clause "Three tiers are the limit" as a fixed limit only; a tighter workflow limit still wins.

Supersedes in part `ADR-generic-subagents-in-docs-bundle`: the clause "A caller that cannot find a generic subagent stops that delegation and reports the missing subagent and its cause" for `orchestrate` and the product review it coordinates only.

Supersedes in part `ADR-role-worker-subagent`: the clause "A caller that cannot find `role-worker` stops that delegation and reports the missing subagent and its cause" for `orchestrate` only.

Supersedes in part `ADR-essential-delegation-package`: the clause "An absent generic subagent still stops that delegation with a report; no consumer falls back to a host's general subagent" for `orchestrate` and the product review it coordinates only.

## 5. Consequences

- **Positive**: A second or third repair can finish a fix, and a host without one subagent type stays usable.
- **Negative / Risks**: A coordinator that misjudges progress can spend more attempts than one. A write by a reader stays
  unnoticed when nothing suggests it. The `reviewer` contract still tells a reviewer that the caller compares, which
  holds for SDD and stays as a deterrent elsewhere.

## 6. Confirmation

`bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py` and
`bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py` check the text. Review only:
whether a coordinator judges well.
