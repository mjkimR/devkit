---
id: PROP-parallel-review-fanout
title: Parallel lens fan-out for review and challenge roles
summary: "For broad review or challenge rounds, independent leaves examine the same change through complementary lenses. The orchestrator records one merged result at the existing stage."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
task_kind: feature
workflow: sdd-proposal
boundaries:
  owns:
    - docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/architecture/ARCH-04-delivery-strategy.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/code-reviewer.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/challenger.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja
    - packages/devkit-spec/tests/integration/bundles/spec/
  excludes:
    - packages/devkit-adaptive/
    - docs/proposals/PROP-execution-size-xl-screening/
---

# [PROP-parallel-review-fanout] Parallel lens fan-out for review and challenge roles

## 1. Background & Hypothesis

`SPEC-spec-wave-execution` lets Planning dispatch independent scouts and Development dispatch disjoint implementers. Each independent code review, reconciliation check or Planning challenge still gives one reviewer the full round. A CLI contract change can span a producer, a caller, tests, generated agent guidance and a Living Spec target. One reviewer must hold those relationships in context or make several serial passes. Separate reviewers following different questions across the same change may find missed defects sooner. Compare single and parallel rounds on the same pinned cases, measuring elapsed time, distinct confirmed defects and duplicate findings the orchestrator must resolve.

## 2. Technical Spike Questions

1. Which observable scope warrants fan-out for each role? Compare a localized fix, a cross-package contract change, a reconciliation with several kinds of target and a proposal affecting several architectural decisions. Specify a reproducible selection threshold, when to add the optional code lens and when the coordination cost favors one reviewer.
2. Can an existing envelope round-trip a merged result with stable finding order, lens provenance, disagreement and role-specific markers? Exercise two reports of the same failure, a P1 alongside a passing lens, and two failures at the same line. Reverify each finding by its recorded position.
3. After a multi-lens first round, when can fresh affected lenses collectively cover the entire fix batch and its effects? Compare with one fresh whole-batch reviewer on the same fixes, including a fix that changes another module. Check round numbering, recurrence and closing records.
4. How does one shared snapshot pair establish a stable review input across concurrent leaves? Exercise a timeout with a leaf still running, a changed HEAD, an edit to an already-dirty file and an untracked creation. Demonstrate quiescence, retry and independent serial fallback without certifying a partial round.

## 3. Proposed Design & Impact

### Dispatch within an existing round

First apply the existing stage and effort policy. Keep a localized round with one whole-scope reviewer. A multi-package diff, numerous reconcile targets or a proposal that spans architectural boundaries can justify parallel review. Select lenses from the work to examine, independently of proposal size labels. For each role, the pair below must collectively cover its full assignment. Every leaf can follow evidence throughout the round's range and relevant contracts.

| Role and stage | Questions assigned to separate leaves |
| --- | --- |
| `code-reviewer` at `review-refine` | **Contract, acceptance criteria and cross-module integration** traces producer-to-consumer behavior against the ACs. **Edge cases, safety, scope extensions and test integrity** examines failures, admitted paths and whether tests could pass incorrectly. Add **Architecture, bundle and agent-output drift** when package boundaries, projected assets or machine-readable output change. |
| `reconcile-reviewer` at `living-spec-draft` | **Normative contracts** compares changed behavior with capabilities, use cases, architecture and accepted ADRs. **Formal documents, traceability and hygiene** checks designs, domain models, operations, the glossary, entrypoints, links and every target or waiver in `reconcile.md`. |
| `challenger` at Planning `spike` | **Codebase feasibility, runtime constraints and failure modes** tests the design against actual entrypoints, supported hosts and recovery paths. **Scope proportionality and delivery boundaries** checks necessity against the guardrails in `AGENTS.md`, independent deliverability, and the exact clauses a Living Spec `Replaces` draft or ADR supersession would change. |

One activity worktree has one orchestrator. The Host orchestrates in direct mode. In local-orchestrated mode the activity worker invokes sibling leaves, with a maximum chain of Host → worker → leaf. Each brief names the same role, stage, effort, exact `diff_scope.base` and `diff_scope.head`, shared contracts and prior round evidence, plus the leaf's lens. Leaves have `x-git-actions: [read]`, make no Git writes and return evidence directly to the orchestrator. For this read-only batch, leaves consume existing check results. If a throwaway probe is necessary, use the existing separate, authorized code-review procedure before completing review.

Quiesce writers and take the existing support-role working-tree snapshot once immediately before dispatch. Wait for all leaves to finish or stop, then take one common post-run snapshot. Verify unchanged HEAD and tree identity, including tracked edits and nonignored untracked files. A failure, timeout, stale pin, missing result, unresolved input or snapshot mismatch holds the round. No partial result counts as a completed round. Retry missing coverage only on a verified identical input. If the input changed, restart the entire round on a newly pinned range. For limited concurrency dispatch sequentially in direct mode or use one fresh independent whole-scope reviewer. Where independent execution is required and unavailable, retain the existing hold.

### Merge and close

Group reports only when they describe the same violated contract, trigger and failure. Keep the highest severity actually assigned by a reviewer, combine evidence and identify the contributing lenses. Another lens reporting no issue cannot cancel a P1. Preserve separate findings for distinct failure conditions and retain conflicting evidence for the existing contested-finding procedure. Preserve `recurs:` and `Decision needed:` markers and keep recorded positions stable for closure.

The orchestrator writes one `review-NN.yaml`, `reconcile-check-NN.yaml` or `challenger-NN.yaml` for the completed round. Record covered lenses in `summary` or `assumptions`, including lenses returning zero findings. Keep the existing `round <N>;` prefix where required. The workflow envelope model already accepts a single range, findings with severity and evidence, free-text summary and assumptions. No production Python, schema or CLI change is expected. Planning should verify this through the existing write/read and closure paths before settling the provenance convention.

Code and Planning close through the existing `reverify --from` procedure. Reconcile closure checks the whole reflection and writes a new `reconcile-check` naming its predecessor. Each high-effort later round uses fresh reviewers and covers the whole batch of fixes and their effects. Lens count never advances round numbering, caps or recovery. See `ADR-review-loop`.

**Non-goals.** Wave ends retain their deterministic checks. Final whole-spec code review follows the waves. Code review and reconcile verification remain at separate stages. New envelope kinds, delegation beyond depth two, adaptive development changes and changes to `PROP-execution-size-xl-screening` or its size predicates and screening are outside scope.

## 4. Lifecycle & Retirement Criteria

Keep the proposal in Backlog until Planning resolves the selection, merge, re-review and failure cases. At plan-accept present a localized control and a broad pinned example, including the merged record and its closure. Use ordinary handoff on acceptance. Verify each role, single-review fallback, late or failed returns, whole-batch coverage and unchanged wave cadence before retiring the implementation work. On rejection use the existing proposal retirement procedure.
