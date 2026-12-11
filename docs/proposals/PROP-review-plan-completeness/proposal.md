---
id: PROP-review-plan-completeness
title: Plan and Task Completeness Verification in Code Review
summary: Add explicit plan.md, tasks.md, and wave-handoff completeness verification to final code review without adding per-wave review or denser handoff boilerplate.
status: reviewing                     # draft | reviewing | accepted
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
    - docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md
    - packages/devkit-spec/tests/integration/bundles/spec/
  excludes:
    - packages/devkit-spec/src/devkit_spec/features/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-review-plan-completeness] Plan and Task Completeness Verification in Code Review

## 1. Background & Hypothesis

`code-reviewer` receives `spec.md`, `plan.md` and `tasks.md` in its payload (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md:18`). The `spec-review` procedure, however, only verifies:

- diff scope and non-goals;
- `[AC-NN]` acceptance criteria;
- check results;
- Living Spec and reimplementability drift (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:25-54`).

Neither `spec-review` nor the `code-reviewer` role names `plan.md`, `tasks.md` or `## Wave handoffs`. Nothing compares the diff against design commitments, task deliverables, or deviations and deferrals recorded between waves.

Static rules and wave gates do not cover this gap either:

- The `RULE-task-coverage` check of `CAP-GOV-spec-rules` statically checks that `[AC-NN]` IDs in `spec.md` and `_Requirements:` in `tasks.md` cover each other (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:1-10`). It does not check whether planned deliverables were implemented.
- Between waves, wave execution runs only declared `_Exit-Check:` commands and the wave's check tier (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/waves.md:5-17`). Independent `code-reviewer` verification runs once, over the whole range. It runs at final `review-refine`, or at step 7 as a whole-spec review when concurrent emulated-host leaf writes contributed. It never runs per wave.

The evidence comes from a scan of the 21 December wave specs (`rg -l "## Wave handoffs" specs/2026-12/*/tasks.md`). They span 1-4 waves, 2-32 tasks and 9-167 handoff lines. Lens fan-out was used in 8 of 21 by `(lens:` tags in review envelopes, or 10 counting summaries that describe multi-lens passes. The scan shows real plan and task omissions and inconsistent severity grading (rechecked at this branch head: `envelopes/scout-02.yaml`):

- **Unapplied cleanup.** Planned cleanup item `S7` was not applied, and the reviewer graded it `P3`. Wave 1 Item 2 had recorded keeping both copies (`specs/2026-12/20261209-docs-compress-sweep/tasks.md:156`, `specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:27-32`).
- **Dropped deferral.** A cross-wave deferral parked in Wave 1 Item 5 was dropped before Wave 3, whose Item 5 reads "none" (`specs/2026-12/20261209-docs-compress-sweep/tasks.md:165-166`, `specs/2026-12/20261209-docs-compress-sweep/envelopes/review-01.yaml:81-84`).
- **Logged violation graded low.** A Wave 1 Item 2 deviation (`list --file`) violated `AC-16` and `CAP-DOCS-document-lookup` but was graded `P2`, not `P1` (`specs/2026-12/20261210-adaptive-orchestration-kernel/tasks.md:102`, `specs/2026-12/20261210-adaptive-orchestration-kernel/envelopes/review-01.yaml:9-14`). It was repaired in a later round (`tasks.md:131`). The point here is the grading.
- **Opportunistic catches.** A planned glossary term removal (`specs/2026-12/20261210-cli-prune-dist/envelopes/review-01.yaml:21-24`) and a partial task omission (`specs/2026-12/20261208-code-cleanup/envelopes/review-01.yaml:9-14`) were caught only opportunistically.

The two obvious alternatives are both disproportionate:

- An independent `code-reviewer` after every wave adds prohibitive subagent cost and latency.
- More per-task boilerplate in `## Wave handoffs` adds volume that is already large:
  - Records already account for 166,401 lines and 70.5% of non-merge commits (`docs/materials/2026-12/20261210-lighter-spec-pipeline/20261210-lighter-spec-pipeline-evidence.md:22-23`).
  - `## Wave handoffs` already runs 9-167 lines.
  - Self-reporting cannot surface omissions the implementer did not notice.
  - Per-task "delivered per plan" ledgers risk anchoring `code-reviewer`, whose mandate is to review unbiased by the implementer's self-assessment (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md:9`).

  *Unverified premise*: the net token cost of denser wave handoffs against the time a final review spends scanning has not been benchmarked.

**Hypothesis**: three changes together will systematically catch wave omissions at final review, without per-wave review cost or denser handoff boilerplate:

- Final `spec-review` derives commitments from `plan.md` and `tasks.md` and audits them against the diff. It then reconciles the `## Wave handoffs` entries as claims to verify.
- `review-loop.md` grades omissions consistently, and disclosure never lowers a level.
- Deferred deliverables carry forward in handoff Item 4 until cleared.

## 2. Technical Spike Questions

- **Q1 (In-intent autonomy vs omission boundary)**: What exact normative wording in `spec-review` Step 2 separates a legitimate in-intent implementation choice (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md:148-150`) from an unacknowledged `plan.md` or `tasks.md` omission? The wording must also distinguish proposal- or PADR-backed commitments from inline `specify`-stage plan details. *Answered by Planning decisions D1-D2.*
- **Q2 (Acceptable rationale location for P3)**: When an executor adjusts or skips a non-contract `plan.md` item within agreed intent, is a reason recorded in `## Wave handoffs` Item 2 enough to prevent a `P3` finding? Or must the reason also appear in `plan.md` or the final report? *Location answered by D5. A recorded reason does not authorize an omission whose purpose is unmet (`q1`, D13).*
- **Q3 (Cross-wave deferred obligations in Item 4 vs Item 5)**: Should cross-wave deferred deliverables carry forward in Item 4 (`Remaining issues`) until cleared, with Item 5 kept informational, while `spec-review` also audits unclosed Item 5 deferrals? *Answered by D6.*
- **Q4 (Living Spec rule updates and `medium`-effort P2 waiver discipline)**: Which clauses of `CAP-DLV-delivery-workflows` and `DESIGN-spec-wave-execution` need updates? Does `medium`-effort self-verified `reverify` need guidance so that `P2` plan omissions are not waived superficially? *Answered by D7, D12 and `target-docs.md`.*

## 3. Proposed Design & Impact

### 1. Exception-only wave handoffs with carry-forward hygiene

- `## Wave handoffs` stays exception-only and never restates on-plan tasks. This applies in `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md` ("Recording a wave attempt"), in section 4.6 of `CAP-DLV-spec-bundles` and in `DESIGN-spec-wave-execution`.
- Item 2 (`Plan deviations and reasons`) records any omitted, deferred or substituted `plan.md` commitment or task deliverable.
- Item 4 (`Remaining issues`) carries forward only what is still owed: each deferred deliverable, and each omission whose purpose (D2) is unmet. Each entry names its clearing task or `unassigned` and stays until a task clears it or a record that drops it exists (D7). An in-intent substitution, whose purpose is met, is recorded in Item 2 only and is never carried. Today only admitted expected failures carry forward (`worker-records.md:50`). Item 5 stays next-wave inputs.

### 2. Final `spec-review` Step 2 expansion

Step 2 of `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:33-37` is retitled `Acceptance criteria and plan completeness`. It applies to every `spec-review` at `review-refine`, the `low`-effort self-review included. Its plan parts apply only where `plan.md` and `tasks.md` exist; a `session` task reviews only the acceptance criteria. It verifies:

1. Every `[AC-NN]` scenario in `spec.md`, edge and error cases included, is tested and passing.
2. Every commitment in `plan.md` is either delivered in the diff or covered by a recorded in-intent reason (D5). The commitments are the components and interfaces, storage and state, error and edge handling, migration or cleanup, and the verification and test plan (the `spec-plan` output sections). The same holds for every checked `tasks.md` item.
   - Commitments come from the versions of `plan.md` and `tasks.md` from before implementation started. In a wave run, that is the first wave's recorded starting HEAD. Edits to either file inside the reviewed range are deviations to verify, not new commitments.
3. Every `## Wave handoffs` attempt's Items 2, 4 and 5 is treated as a claim to verify, never as evidence. Each deviation, deferral and remaining issue is either resolved in the final state or covered as the D7 record rule says.

The procedure text in Step 2 and in `code-reviewer.md` gives the reading order (D3). The capability rule states only the result.

An in-intent guard, the purpose test (D2), keeps sound implementation choices from being reported as omissions. It cites the agreed-intent implementation freedom of `sdd-spec-feature.md:150`.

`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md` names the plan and handoff inputs and their reading order, consistent with its unbiased mandate. The `code-reviewer` row of `CAP-DLV-delivery-roles` follows it.

### 3. Lens fan-out hint

In `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md`, the `contract` lens keeps `Steps 1-2`, which now include plan completeness. `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` stays unchanged: no size or wave-count threshold. One clause notes that a range accumulated over several waves may slice `contract` by area. It is an example of choosing lenses from the work, not a trigger.

### 4. Omission severity

The code-review column of the `review-loop.md` severity table (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md:57-61`) becomes:

- **`P1`**: unchanged. It covers a violated acceptance criterion or contract (an accepted ADR, which a PADR becomes at handoff, included), a correctness defect, data loss or a security issue.
- **`P2`**: a defect with a workaround. It also covers an omission whose purpose (D2) is unmet while the acceptance criteria and contracts hold. That includes a `plan.md` commitment or checked task left undone, and a deferral still carried at final review with no D7 record. A reason recorded in Item 2, `plan.md` or envelope assumptions alone does not lower it (D13).
- **`P3`**: an improvement. It also covers an in-intent change to a `plan.md` commitment with no reason recorded where D5 says, and an omission for which the reviewer cannot quote a purpose.
- **Disclosure never lowers a defect (D4).** One sentence adds that a `P1` or `P2` stays at its level when a handoff, `plan.md` or an envelope records it. A short calibration example follows: a logged deviation that breaks an acceptance criterion is `P1`. A recorded reason still settles an in-intent change whose purpose is met.

### 5. Verification and guidance tests

- Update guidance contract tests under `packages/devkit-spec/tests/integration/bundles/spec/`. The pinned strings are in `test_review_fanout_guidance.py:39`, `test_effort_procedure.py:85-106`, `test_role_contracts.py:139-154,411-415` and `test_bundle_budgets.py`. Add pins for the new Step 2 items, the Item 4 deferral carry and the disclosure sentence, and cite each new rule's test path in its rule.
- Sync `CAP-DLV-delivery-workflows`, `CAP-DLV-delivery-roles`, `CAP-DLV-spec-bundles`, `UC-handle-delivery-problems-and-exceptions` and `DESIGN-spec-wave-execution` as `target-docs.md` lists.

### Planning decisions

- **D1, commitment classes.** Three kinds of commitment go straight to `P1` when violated: an `[AC-NN]`, a Living Spec contract and an accepted ADR. That includes each PADR, which handoff promotes into `docs/decisions/`. Every other `plan.md` commitment and every checked task is judged by the purpose test (D2).
  - Why: `ADR-review-loop` fixes one `P1` definition per review kind. The draft's separate "settled proposal decision" `P1` clause is therefore dropped, because a proposal decision reaches the spec only as an AC, a contract, an ADR or plan text.
- **D2, purpose test.** A purpose is something the finding can cite or quote. It is an `[AC-NN]`, a Living Spec contract or ADR, or a rationale sentence written in `plan.md`, `tasks.md` or the proposal.
  - A change to a commitment is in-intent when its purpose is still met by other means.
  - An omission is `P2` only when the finding quotes the purpose left unmet. Without such a purpose it is at most `P3`.
  - The commitment's own aim never counts as its purpose, which keeps the test from being circular.
  - Source: adapted from the `moonshot` return as better and blocked by no rule (`materials/20261211-review-plan-completeness-moonshot.md`).
- **D3, review order as procedure, result as rule.** `spec-review` Step 2 and `code-reviewer.md` tell the reviewer to list commitments from `plan.md` and the task list before reading `## Wave handoffs`, then to treat handoff entries as claims. This order serves the `code-reviewer` mandate of review "unbiased by the implementer's self-assessment" (`code-reviewer.md:9`).
  - The capability rule states only the result, because no check can observe the order.
  - No new reviewer output: the review envelope still carries findings only.
- **D4, disclosure never lowers a defect.** A `P1` or `P2` keeps its level when it was recorded. A recorded reason settles only an in-intent change whose purpose is met, as D5 says.
  - The rejected disclosure-blind grading (moonshot F) stays rejected.
- **D5, reason locations.** At review time, a reason counts as recorded when it is in `plan.md`, in a `## Wave handoffs` Item 2 or in an envelope's assumptions.
  - `sdd-spec-feature.md:150` and Scenario 3 of `UC-handle-delivery-problems-and-exceptions` (:122-123) each gain the wave handoff in their list. Their rule, `CAP-DLV-delivery-workflows#no-development-direction-gate`, says only "recorded" and is unchanged.
  - The final report is written after `review-refine`, so it cannot prevent a finding. A `P3` is closed by recording the reason, or by the final report as today.
- **D6, deferral carry.** Item 4 carries what is still owed (design §1). Item 5 stays next-wave inputs.
  - Because older journals park deferrals in Item 5, the review audits Items 2, 4 and 5 of every attempt.
  - `waves.md` is unchanged: its carry (`waves.md:15`) applies only to expected failures, and the orchestrator records handoffs by `worker-records.md`.
- **D7, records that drop or carry an obligation (Q4).** No `medium`-specific mechanism is added: `review-loop.md` already requires a reason for every `P2`/`P3` waiver, at every effort. The same wording serves both the Item 4 carry and the waiver of a `P2` omission. An obligation is dropped or carried only by one of these records:
  - an `answer` envelope entry (`by: user` or `by: host`);
  - a `resolution` envelope;
  - a feedback ID or a draft proposal ID for the follow-up that carries it.

  At final review, a deferral that is still carried without such a record is `P2`. The feedback branch keeps this cheap and matches rule 7's "a non-blocking improvement is reported as feedback".
- **D8, no PADR.** No accepted ADR changes. `ADR-review-loop` fixes only one `P1` definition per review kind, which D1 keeps. The `P2`/`P3` cells and review procedure are guidance under `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`, which already declares severity at every effort.
- **D9, boundaries.**
  - `workflows/sdd-spec-feature.md` and `UC-handle-delivery-problems-and-exceptions` are added to `owns` for D5.
  - `CAP-DLV-delivery-roles` and `CAP-DLV-spec-bundles` are already within `docs/capabilities/delivery/`.
  - `spec-delegate/references/payload.md` is unchanged, since the `code-reviewer` payload already carries `plan.md` and `tasks.md`.
- **D10, budget.** `worker-records.md` is 11,211 bytes against the 12,288-byte skill budget (`test_bundle_budgets.py:17`). Its addition stays under about 1 KB. Overflow belongs in `review-loop.md` or `spec-review`, never in a budget raise.
- **D11, alternatives not taken.** The rest of the `moonshot` return is material only (`materials/20261211-review-plan-completeness-moonshot.md`):
  - plan-time omission probes;
  - a closure wave;
  - a predicted-footprint diff;
  - adversarial two-phase grading;
  - a four-verdict inventory in the review output.
- **D12, rule triggers.** The new capability rules trigger on any `spec-review` at `review-refine`, the `low`-effort self-review included, not only on a `code-reviewer` pass.
- **D13, a recorded reason does not dispose of an unmet purpose (`q1`, by the user).** A reason recorded in Item 2, `plan.md` or envelope assumptions alone never disposes of an omission whose purpose (D2) is unmet. The omission stays `P2` and stays carried in Item 4 until a task clears it or a D7 record (an answer, a resolution, or a follow-up feedback or draft proposal ID) disposes of it.
  - Disclosure stays separate from authorization, consistent with D4. The draft's "without documented justification" wording is dropped. The feedback path keeps the disposal cheap.
  - A recorded reason still settles an in-intent change whose purpose is met (D5).

### Non-Goals

- Independent `code-reviewer` passes after every wave, or new workflow stages.
- Per-task `plan.md` completion checklists in `## Wave handoffs`.
- Mandatory size or wave-count thresholds for `lens-fan-out.md`.
- Deterministic CLI checks for untouched `_Boundary:` paths in `devkit spec worker inspect` or `devkit spec wave check`. Such detection would be low-recall and noisy:
  - `worker inspect` runs after the turn and requires a committed `worker-NN.yaml` (`packages/devkit-spec/src/devkit_spec/features/worker/usecases/inputs.py:200-209`).
  - `_Boundary:` is an estimate (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md:15`).
  - 68 of 187 (36%) December wave `_Boundary:` entries use directory prefixes.
  - The observed omissions occurred inside modified tasks, where zero-diff boundary detection cannot see them.
- Changes to `spec-plan`, `spec-tasks` or the `plan.md` template (for example, mandatory omission probes).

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
