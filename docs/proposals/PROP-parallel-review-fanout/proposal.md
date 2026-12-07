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
   - **Answer.** No threshold. The user's direction for this Planning prefers orchestrator discretion where a restriction protects against no concrete failure, and no evidence shows a threshold prevents one: a single whole-scope reviewer is already valid for every pass, so choosing it never loses coverage. Guidance in `review-loop.md` names when a split helps (a range crossing packages or capability areas, many reconcile target kinds, a proposal spanning several architectural boundaries) and when one reviewer suffices (a localized change). Correctness rests on whole-assignment coverage, one stable input and no partial round.
2. Can an existing envelope round-trip a merged result with stable finding order, lens provenance, disagreement and role-specific markers? Exercise two reports of the same failure, a P1 alongside a passing lens, and two failures at the same line. Reverify each finding by its recorded position.
   - **Answer.** Yes, with no code change (`materials/envelope-roundtrip-probe.md`): a merged `review` and `challenger` round wrote, reread and closed by position, refusing a repeated closure. Lens tags go on `evidence`, since `recurs:` must start `issue`; covered lenses go in `assumptions`.
3. After a multi-lens first round, when can fresh affected lenses collectively cover the entire fix batch and its effects? Compare with one fresh whole-batch reviewer on the same fixes, including a fix that changes another module. Check round numbering, recurrence and closing records.
   - **Answer.** Rule 15 of `CAP-DLV-delivery-workflows` already requires each later round to cover every fix and what it affects. Fresh lens leaves that together cover that whole batch meet it exactly as one fresh reviewer does; the orchestrator may choose either. The round is the envelope, so numbering, caps, `recurs:` and the closing `reverify` or `reconcile-check` are unchanged (`materials/rule-clause-inventory.md`).
4. How does one shared snapshot pair establish a stable review input across concurrent leaves? Exercise a timeout with a leaf still running, a changed HEAD, an edit to an already-dirty file and an untracked creation. Demonstrate quiescence, retry and independent serial fallback without certifying a partial round.
   - **Answer.** The existing `spec-delegate` snapshot (tree from a temporary index, then `git diff --name-only`) sees tracked edits, an edit to an already-dirty file and untracked creations, and its test runs it in a temporary repository (`materials/snapshot-and-host-evidence.md`). One snapshot before the first dispatch and one after every leaf stops bracket a read-only batch when the orchestrator writes nothing between them; any nonempty diff fails the batch, so per-leaf attribution is unnecessary. A failed, timed-out, still-running or missing leaf leaves the pass incomplete; retry needs the identical verified input, otherwise the whole pass reruns on a new pin or as one reviewer.

## 3. Proposed Design & Impact

### Dispatch within an existing round

First apply the existing stage and effort policy. Whether to split a pass, into which lenses and how many run at once is the orchestrator's judgment; no threshold requires or forbids it, and one whole-scope reviewer stays valid for every pass. Guidance: a localized round keeps one reviewer; a multi-package diff, numerous reconcile targets or a proposal that spans architectural boundaries can justify parallel review. Select lenses from the work to examine, independently of proposal size labels. The table gives recommended lens sets; whatever lenses are chosen must collectively cover the role's full assignment. Every leaf can follow evidence throughout the round's range and relevant contracts.

| Role and stage | Questions assigned to separate leaves |
| --- | --- |
| `code-reviewer` at `review-refine` (`spec-review` steps) | **Contract, acceptance criteria and cross-module integration** (Steps 1-2) traces producer-to-consumer behavior against the ACs. **Edge cases, safety, scope extensions and test integrity** (Step 3) examines failures, admitted paths and whether tests could pass incorrectly; it also owns Step 4 drift unless a third lens takes it. **Architecture, bundle, agent-output and responsibility-assessment drift** (Step 4) is split out when package boundaries, projected assets or machine-readable output change. |
| `reconcile-reviewer` at `living-spec-draft` (contract procedure list) | **Normative contracts** compares changed behavior with capabilities, use cases, architecture and accepted ADRs. **Formal documents, traceability and hygiene** checks designs, domain models, operations, the glossary, entrypoints, links and every target or waiver in `reconcile.md`. |
| `challenger` at Planning `spike` (contract items 1-6) | **Feasibility, failure modes and contract conflicts** (items 3-5: failure conditions, contract conflicts including the exact clauses a `Replaces` draft or ADR supersession would change, unverifiable claims) tests the design against actual entrypoints, supported hosts and recovery paths. **Necessity, proportionality and hidden decisions** (items 1, 2 and 6) checks necessity against the guardrails in `AGENTS.md`, simpler alternatives, independent deliverability and choices the user has not made. |

One activity worktree has one orchestrator. The Host orchestrates in direct mode. In local-orchestrated mode the activity worker invokes sibling leaves, with a maximum chain of Host → worker → leaf. Each brief names the same role, stage, effort, exact `diff_scope.base` and `diff_scope.head`, shared contracts and prior round evidence, plus the leaf's lens. Leaves have `x-git-actions: [read]`, make no Git writes and return evidence directly to the orchestrator. For this read-only batch, the orchestrator reruns missing or stale checks before dispatch and leaves consume those results. If a throwaway probe is necessary, use the existing separate, authorized code-review procedure before completing review.

Quiesce writers and take the existing support-role working-tree snapshot once immediately before dispatch. Wait for every leaf to return or for its termination to be confirmed, then take one common post-run snapshot; an unconfirmed termination fails the batch. Verify unchanged HEAD and tree identity, including tracked edits and nonignored untracked files. A failure, timeout, stale pin, missing result, unresolved input or snapshot mismatch holds the round. No partial result counts as a completed round. Retry missing coverage only on a verified identical input: the rerun's own first snapshot equals the batch's. If the input changed, restart the entire round on a newly pinned range. For limited concurrency dispatch sequentially in direct mode or use one fresh independent whole-scope reviewer. Where independent execution is required and unavailable, retain the existing hold.

### Merge and close

Group reports only when they describe the same violated contract, trigger and failure. Keep the highest severity actually assigned by a reviewer, combine evidence and tag each evidence item with its contributing lens. Another lens reporting no issue cannot cancel a P1. Preserve separate findings for distinct failure conditions and retain conflicting evidence for the existing contested-finding procedure. Preserve `recurs:` and `Decision needed:` markers and keep recorded positions stable for closure.

The orchestrator writes one `review-NN.yaml`, `reconcile-check-NN.yaml` or `challenger-NN.yaml` for the completed round. Record every lens with the procedure items it owned in `assumptions`, including lenses returning zero findings. Keep the existing `round <N>;` prefix where required. The workflow envelope model already accepts a single range, findings with severity and evidence, free-text summary and assumptions. No production Python, schema or CLI change is expected. Planning verified this through the existing write/read and closure paths (`materials/envelope-roundtrip-probe.md`).

Code and Planning close through the existing `reverify --from` procedure. Reconcile closure checks the whole reflection and writes a new `reconcile-check` naming its predecessor. Each high-effort later round uses fresh reviewers and covers the whole batch of fixes and their effects. Lens count never advances round numbering, caps or recovery. See `ADR-review-loop`.

**Non-goals.** Wave ends retain their deterministic checks. Final whole-spec code review follows the waves. Code review and reconcile verification remain at separate stages. New envelope kinds, delegation beyond depth two, adaptive development changes and changes to `PROP-execution-size-xl-screening` or its size predicates and screening are outside scope.

## 4. Lifecycle & Retirement Criteria

Planning resolved the selection, merge, re-review and failure cases (§2). At plan-accept present the merged-record probe and its closure (`materials/envelope-roundtrip-probe.md`) and the rule drafts in `target-docs.md`. Use ordinary handoff on acceptance. Verify each role, single-review fallback, late or failed returns, whole-batch coverage and unchanged wave cadence before retiring the implementation work. On rejection use the existing proposal retirement procedure.

## 5. Planning decisions

- **Orchestrator discretion, no selection threshold** (user direction for this Planning: trust-based orchestration; loosen restrictions that protect against no concrete failure). Integrity requirements that do protect correctness stay mandatory: whole-assignment coverage, one stable pinned input with a snapshot pair, and no partial round recorded as a pass.
- **Living Spec scope narrowed** to two new rules (`CAP-DLV-delivery-workflows`, `CAP-DLV-delivery-roles`) and two §4.1 edits. Rule 15, `ADR-review-loop`, `CAP-DLV-proposal-planning` and `ARCH-04-delivery-strategy` stay unchanged; `target-docs.md` gives each reason. `CAP-DLV-proposal-planning` and `ARCH-04-delivery-strategy` left `boundaries.owns`.
- **No PADR.** The change applies the existing review-loop decision to several leaves and adds no lasting policy beyond the two capability rules.
- **Lens provenance** is tagged on `evidence`, not as an `issue` prefix, so `recurs:` keeps its position.
- **Code-review probes** use a per-lens subdirectory of the round's probe path.
- **Folded `challenger-01`** (all four findings): lenses name the procedure items they own and the envelope maps each lens to its items; the recommended sets now cover every item (challenger items 1-6, `spec-review` Step 4); the probe was rerun with the adopted convention; a leaf counts as stopped only on confirmed termination and a lens rerun matches the batch's first snapshot; the orchestrator reruns checks before dispatch; a combined finding is in scope when any evidence path is in the round's diff.

