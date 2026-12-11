---
id: PROP-review-plan-completeness
title: Plan and Task Completeness Verification in Code Review
summary: Add explicit plan.md, tasks.md, and wave-handoff completeness verification to final code review without adding per-wave review or denser handoff boilerplate.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/capabilities/delivery/
    - docs/designs/delivery/DESIGN-spec-wave-execution/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md
    - packages/devkit-spec/tests/integration/bundles/spec/
  excludes:
    - packages/devkit-spec/src/devkit_spec/features/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-review-plan-completeness] Plan and Task Completeness Verification in Code Review

## 1. Background & Hypothesis

Although `code-reviewer` receives `spec.md`, `plan.md`, and `tasks.md` in its payload (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md:18`), the `spec-review` procedure only verifies diff scope and non-goals, `[AC-NN]` acceptance criteria, check results, and Living Spec/reimplementability drift (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:25-54`). It has no explicit check comparing the diff against `plan.md` design commitments, `tasks.md` task deliverables, or `## Wave handoffs` deviations and remaining issues.

Static rules and wave gates do not cover this gap either:
- `RULE-task-coverage` statically checks that `[AC-NN]` IDs in `spec.md` and `_Requirements:` in `tasks.md` cover each other (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:1-11`), not whether planned deliverables were actually implemented.
- Wave execution runs only per-task `_Exit-Check:` commands and fast checks between waves, deferring independent `code-reviewer` verification to final `review-refine` over the accumulated range (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/waves.md:5-17`).

An empirical scan of the 21 December wave specs (`rg -l "## Wave handoffs" specs/2026-12/*/tasks.md`; spanning 1–4 waves, 2–32 tasks, and 9–167 handoff lines; lens fan-out used in 9 of 21, 43%) shows both real plan/task omissions and inconsistent severity grading:
- Planned cleanup item `S7` went unapplied and was graded `P3` even though Wave 1 Item 2 recorded keeping both copies (`specs/2026-12/20261209-docs-compress-sweep/tasks.md:156`, `specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:27-32`).
- A cross-wave deferral parked in Wave 1 Item 5 was dropped before Wave 3 (`specs/2026-12/20261209-docs-compress-sweep/tasks.md:165-167`, `specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:81-84`).
- A Wave 1 Item 2 deviation (`list --file`) that violated `AC-16` and `CAP-DOCS-document-lookup` was graded `P2` instead of `P1` (`specs/2026-12/20261210-adaptive-orchestration-kernel/tasks.md:102`, `specs/2026-12/20261210-adaptive-orchestration-kernel/envelopes/review-01.yaml:9-14`).
- Planned glossary term removal (`specs/2026-12/20261210-cli-prune-dist/envelopes/review-01.yaml:21-24`) and a partial task omission (`specs/2026-12/20261208-code-cleanup/envelopes/review-01.yaml:9-14`) were caught only opportunistically by reviewers.

Running an independent `code-reviewer` after every wave or increasing per-task boilerplate in `## Wave handoffs` are both disproportionate:
- Per-wave independent review adds prohibitive subagent cost and latency.
- Repository records already account for 166,401 lines and 70.5% of non-merge commits (`docs/materials/2026-12/20261210-lighter-spec-pipeline/20261210-lighter-spec-pipeline-evidence.md:22-23`), `## Wave handoffs` already runs 9–167 lines, self-reporting cannot surface unnoticed omissions, and per-task "delivered per plan" ledgers risk anchoring `code-reviewer` against its mandate to review unbiased by the implementer's self-assessment (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md:9`). *Unverified premise*: the exact net token-cost delta between denser wave handoffs and final-review scan time has not been benchmarked.

**Hypothesis**: Explicitly auditing `plan.md` commitments, `tasks.md` deliverables, and wave-handoff deviations/deferrals during final `spec-review` (Step 2 + `contract` lens), defining unambiguous three-tier omission severity in `review-loop.md`, and tightening exception-only carry-forward rules in `worker-records.md` will systematically catch wave omissions at final review without per-wave review cost or denser handoff boilerplate.

## 2. Technical Spike Questions

- **Q1 (In-intent autonomy vs omission boundary)**: What exact normative wording in `spec-review` Step 2 separates a legitimate in-intent implementation choice (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md:148-150`) from an unacknowledged `plan.md` or `tasks.md` omission, including distinguishing proposal/PADR-backed commitments from inline `specify`-stage plan details?
- **Q2 (Acceptable rationale location for P3)**: When an executor legitimately adjusts or skips a non-contract `plan.md` item within agreed intent, does a recorded rationale in `## Wave handoffs` Item 2 prevent a `P3` finding, or must the rationale also be reflected in `plan.md` or the final report (`specs/2026-12/20261209-docs-compress-sweep/tasks.md:156` vs `specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:27-31`)?
- **Q3 (Cross-wave deferred obligations in Item 4 vs Item 5)**: Should `worker-records.md` and `DESIGN-spec-wave-execution` require cross-wave deferred deliverables to carry forward in Item 4 (`Remaining issues`) until cleared—keeping Item 5 informational—while `spec-review` also audits any unclosed Item 5 deferrals?
- **Q4 (Living Spec rule updates and `medium`-effort P2 waiver discipline)**: Which clauses of `CAP-DLV-delivery-workflows` (including `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` and `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass`) and `DESIGN-spec-wave-execution` require updates, and does `medium`-effort self-verified `reverify` need explicit guidance so `P2` plan omissions are not waived superficially?

## 3. Proposed Design & Impact

### 1. Exception-only wave handoffs with carry-forward hygiene
- In `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md:46-52` and `DESIGN-spec-wave-execution`, keep `## Wave handoffs` exception-only (do not restate on-plan tasks).
- Clarify Item 2 (`Plan deviations and reasons`) to explicitly include any omitted, deferred, or substituted `plan.md` or task deliverable.
- Clarify that deferred cross-wave deliverables must carry forward in Item 4 (`Remaining issues`) until cleared so they are not dropped between waves.

### 2. Final `spec-review` Step 2 expansion and `lens-fan-out` multi-wave hint
- Expand and retitle Step 2 in `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:33-37` (`Acceptance criteria and plan completeness`) to verify, whenever `plan.md` and `tasks.md` exist (degrading cleanly at `session` depth where neither exists):
  1. Every `[AC-NN]` scenario in `spec.md`, edge and error cases included, is tested and passing.
  2. Explicit `plan.md` commitments (component interfaces, error/edge handling, migration/cleanup items, verification plan) are implemented or have an authorized, recorded rationale.
  3. Checked `tasks.md` task deliverables are reflected in the diff.
  4. `## Wave handoffs` Items 2, 4, and any unclosed Item 5 deferrals are reconciled and resolved in the final state.
- Include an explicit in-intent autonomy guard referencing agreed-intent implementation freedom (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md:148-150`) so sound in-intent implementation choices that satisfy ACs and contracts are not flagged as omissions.
- In `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md:5-10`, keep `contract` lens owning `Steps 1-2` and preserve `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` (no mandatory size or wave-count threshold); add a non-mandatory split hint for multi-wave accumulated diffs with many tasks, including slicing `contract` by domain or area (`specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:7,95`).

### 3. Three-tier omission severity grading
Update code-review severity criteria in `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md:55-62`:
- **`P1`**: Any omission or wave-handoff deviation that violates an `[AC-NN]`, Living Spec contract, or settled proposal/PADR decision, or introduces a correctness, data, or security defect; logging a deviation in a handoff never downgrades a contract violation from `P1` to `P2`.
- **`P2`**: An explicit `plan.md` commitment, `tasks.md` deliverable, or planned cleanup/test item omitted without documented justification while ACs and contracts still hold, or a wave-handoff inconsistency with later waves leaving non-breaking residue.
- **`P3`**: A sound in-intent implementation change that satisfies ACs and contracts but lacks recorded rationale.

### 4. Verification & Guidance Tests
- Add and update guidance contract tests under `packages/devkit-spec/tests/integration/bundles/spec/` (including `test_review_fanout_guidance.py` and `test_wave_dispatch_guidance.py`) and sync `CAP-DLV-delivery-workflows` and `DESIGN-spec-wave-execution`.

### Non-Goals
- Running independent `code-reviewer` passes after every wave or adding new workflow stages.
- Requiring per-task `plan.md` completion checklists in `## Wave handoffs`.
- Enforcing mandatory size or wave-count thresholds for `lens-fan-out.md`.
- Adding deterministic CLI checks for untouched `_Boundary:` paths in `devkit spec worker inspect` or `devkit spec wave check`: `worker inspect` runs post-turn and requires a committed `worker-NN.yaml` (`packages/devkit-spec/src/devkit_spec/features/worker/usecases/inputs.py:200-209`), `_Boundary:` is an estimate (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md:15`), 68 of 187 (36%) December wave `_Boundary:` lines use directory prefixes, and observed omissions occurred inside modified tasks, making zero-diff boundary detection low-recall and noisy.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr review-plan-completeness "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan review-plan-completeness --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept review-plan-completeness --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff review-plan-completeness.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-review-plan-completeness --discard deletes the Planning branch unmerged.
-->
