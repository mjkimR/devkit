---
id: SPEC-review-plan-completeness
title: Plan and Task Completeness Verification in Code Review
summary: Add explicit plan.md, tasks.md, and wave-handoff completeness verification to final code review without adding per-wave review or denser handoff boilerplate.
status: in-progress
created: 2026-12-11
related_capabilities:
  - CAP-DLV-delivery-workflows
  - CAP-DLV-delivery-roles
  - CAP-DLV-spec-bundles
related_usecases:
  - UC-handle-delivery-problems-and-exceptions
workflow: sdd-spec-feature
---

# [SPEC-review-plan-completeness] Plan and Task Completeness Verification in Code Review

## 1. Problem Statement & Motivation

Handed off from proposal PROP-review-plan-completeness on 2026-12-11.
- **Preserved Materials**: `docs/materials/2026-12/20261211-review-plan-completeness`
- Target Docs Blueprint: `PROP-review-plan-completeness-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

`code-reviewer` receives `spec.md`, `plan.md` and `tasks.md` in its payload (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md:18`). The `spec-review` procedure, however, only verifies:

- diff scope and non-goals;
- `[AC-NN]` acceptance criteria;
- check results;
- Living Spec and reimplementability drift (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:25-54`).

Neither `spec-review` nor the `code-reviewer` role names `plan.md`, `tasks.md` or `## Wave handoffs`. Nothing compares the diff against design commitments, task deliverables, or deviations and deferrals recorded between waves.

Static rules and wave gates do not cover this gap either:

- The `RULE-task-coverage` check of `CAP-GOV-spec-rules` statically checks that `[AC-NN]` IDs in `spec.md` and `_Requirements:` in `tasks.md` cover each other (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:1-10`). It does not check whether planned deliverables were implemented.
- Between waves, wave execution runs only declared `_Exit-Check:` commands and the wave's check tier (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/waves.md:5-17`). Independent `code-reviewer` verification runs once, over the whole range. It runs at final `review-refine`, or at step 7 as a whole-spec review when concurrent emulated-host leaf writes contributed. It never runs per wave.

The evidence comes from a scan of the 21 December wave specs (`rg -l "## Wave handoffs" specs/2026-12/*/tasks.md`). They span 1-4 waves, 2-32 tasks and 9-167 handoff lines. Lens fan-out was used in 8 of 21 by `(lens:` tags in review envelopes, or 10 counting summaries that describe multi-lens passes. The scan shows real plan and task omissions and inconsistent severity grading (rechecked at this branch head: historical Git `ba9fbd171c0735f4be51b49d75bc2dd3b6ad717f:docs/proposals/PROP-review-plan-completeness/envelopes/scout-02.yaml`):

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

## 2. User Stories

- **US-1**: As a final reviewer (`code-reviewer` or the `low`-effort self-review), I want to list the commitments of
  `plan.md` and the checked tasks before I read `## Wave handoffs`, so that omissions the implementer did not notice
  surface without anchoring on the implementer's self-assessment.
- **US-2**: As a final reviewer, I want one severity rule for omissions and a rule that disclosure never lowers a
  defect, so that a recorded deviation that breaks a contract is graded `P1` and a purposeless omission at most `P3`.
- **US-3**: As a wave orchestrator, I want each handoff to record omitted, deferred or substituted deliverables in
  item 2 and carry what is still owed in item 4, so that a deferral cannot vanish between waves while handoffs stay
  exception-only.
- **US-4**: As an executor making an in-intent choice during a wave run, I want a wave handoff's item 2 to count as a
  recorded reason, so that the review sees the reason before the final report exists.

`UC-handle-delivery-problems-and-exceptions` Scenario 3 changes its reason list for US-4.

## 3. Non-Goals

1. **Scope Excluded**: no independent `code-reviewer` pass after every wave and no new workflow stage.
2. **Scope Excluded**: no per-task `plan.md` completion checklist in `## Wave handoffs`; the handoff stays
   exception-only.
3. **Scope Excluded**: no size or wave-count threshold in `lens-fan-out.md`.
4. **Scope Excluded**: no deterministic CLI check for untouched `_Boundary:` paths in `devkit spec worker inspect` or
   `devkit spec wave check`, and no Python change under `packages/devkit-spec/src/devkit_spec/features/`.
   - **Rationale**: `_Boundary:` is an estimate, 36% of December wave boundaries are directory prefixes, and the
     observed omissions sat inside modified tasks, where zero-diff detection cannot see them.
5. **Scope Excluded**: no change to `spec-plan`, `spec-tasks`, the `plan.md` template, `waves.md` or
   `spec-delegate/references/payload.md`.
6. **Scope Excluded**: no ADR or PADR; the code-review `P1` definition of `ADR-review-loop` is kept (D8).

## 4. Acceptance Criteria & Behavioral Contracts

Paths below are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, tests under
`packages/devkit-spec/tests/integration/bundles/spec/`.

### [AC-01] Final review verifies plan completeness
- **Given** the `spec` bundle sources
- **When** `skills/spec-review/SKILL.md` is read
- **Then** Step 2 is titled `Acceptance criteria and plan completeness`, applies to every review at `review-refine`
  (the `low`-effort self-review included) and limits its plan parts to a Unit with `plan.md` and `tasks.md`
- **And** it lists commitments from `plan.md` and the checked tasks as written before implementation started (in a
  wave run, at the first wave's recorded starting HEAD), treats edits to them inside the reviewed range as deviations
  to verify, and requires each commitment to be delivered or covered by a reason recorded in `plan.md`, a wave
  handoff's item 2 or an envelope's assumptions
- **And** it orders the reading (commitments before `## Wave handoffs`), treats items 2, 4 and 5 of every attempt as
  claims to verify, and states the purpose test that keeps an in-intent choice from being reported as an omission
- **And** the Report block still contains `severity: "P2"`.

### [AC-02] The code reviewer names the plan inputs and their order
- **Given** `roles/code-reviewer.md`
- **When** it is read
- **Then** it names `plan.md`, `tasks.md` and `## Wave handoffs` as inputs, lists commitments before reading the
  handoffs and treats handoff entries as claims to verify, never as evidence.

### [AC-03] Omission severity and disclosure
- **Given** `skills/spec/references/review-loop.md` section 3
- **When** the code-review column is read
- **Then** `P1` is unchanged; `P2` adds an omission whose quoted purpose is unmet while acceptance criteria and
  contracts hold, including an undone commitment or checked task and a deferral still carried at final review with
  no disposing record; `P3` adds an in-intent change with no recorded reason and an omission without a quotable
  purpose
- **And** the section states that disclosure never lowers a defect, with one calibration example (a logged deviation
  that breaks an acceptance criterion is `P1`), and names the records that dispose of or carry an obligation: an
  `answer` entry, a `resolution`, or a follow-up feedback or draft proposal ID.

### [AC-04] Wave handoffs record deviations and carry owed deliverables
- **Given** `skills/spec/references/worker-records.md` "Recording a wave attempt"
- **When** items 2 and 4 are read
- **Then** item 2 records any omitted, deferred or substituted `plan.md` commitment or task deliverable; item 4
  carries every deferred deliverable and every omission with an unmet purpose until a task clears it or a disposing
  record exists, each with its clearing task or `unassigned`, beside the existing expected-failure carry
- **And** the section states that the handoff restates no on-plan task
- **And** `test_bundle_budgets.py` passes with no budget raise and the file grows by at most 1,024 bytes.

### [AC-05] Lens fan-out covers plan completeness without a threshold
- **Given** `skills/spec/references/lens-fan-out.md`
- **When** the `code-reviewer` row is read
- **Then** the `contract` lens owns Steps 1-2 against the acceptance criteria and plan commitments, one clause notes
  that a range accumulated over several waves may slice `contract` by area, and "no size or scope threshold" still
  holds.

### [AC-06] A wave handoff is a recorded reason location
- **Given** `workflows/sdd-spec-feature.md` "Development runs on the agreed intent"
- **When** its reason list is read
- **Then** it reads "in `plan.md`, a wave handoff's item 2, an envelope's assumptions or the final report".

### [AC-07] The Living Spec states the result
- **Given** the targets of `PROP-review-plan-completeness-target`
- **When** the change lands
- **Then** `CAP-DLV-delivery-workflows` holds rules 29-34 (**Plan commitments verified at final review**, **Handoff
  entries are claims**, **An omission quotes its purpose**, **Disclosure never lowers a defect**, **Wave deviations
  recorded**, **Owed deliverables carry forward**) as current behavior, each citing its evidence test
- **And** the `code-reviewer` row of `CAP-DLV-delivery-roles`, section 4.6 of `CAP-DLV-spec-bundles`, Scenario 3 of
  `UC-handle-delivery-problems-and-exceptions` and the handoff-item sentence of `DESIGN-spec-wave-execution` match
  the guidance
- **And** `uv run devkit rules check` exits 0.

### [AC-08] Guidance tests pin the contract
- **Given** the guidance tests
- **When** `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/` runs
- **Then** it exits 0, with a new `test_review_plan_completeness_guidance.py` pinning AC-01, AC-02, AC-05 and AC-06,
  and `test_effort_procedure.py` and `test_role_contracts.py` pinning AC-03 and AC-04.

## Assumptions

- The rule drafts of `PROP-review-plan-completeness-target` land without the `[planned]` marker, because this Unit
  implements them; their wording follows the drafts.
- Byte growth of `worker-records.md` (D10) is the before/after measurement; its baseline is the handoff head
  `ddab328c9` (11,211 bytes).

## 5. Planning decisions

- **D1, commitment classes.** Three kinds of commitment go straight to `P1` when violated: an `[AC-NN]`, a Living Spec contract and an accepted ADR. That includes each PADR, which handoff promotes into `docs/decisions/`. Every other `plan.md` commitment and every checked task is judged by the purpose test (D2).
  - Why: `ADR-review-loop` fixes one `P1` definition per review kind. The draft's separate "settled proposal decision" `P1` clause is therefore dropped, because a proposal decision reaches the spec only as an AC, a contract, an ADR or plan text.
- **D2, purpose test.** A purpose is something the finding can cite or quote. It is an `[AC-NN]`, a Living Spec contract or ADR, or a rationale sentence written in `plan.md`, `tasks.md` or the proposal.
  - A change to a commitment is in-intent when its purpose is still met by other means.
  - An omission is `P2` only when the finding quotes the purpose left unmet. Without such a purpose it is at most `P3`.
  - The commitment's own aim never counts as its purpose, which keeps the test from being circular.
  - Source: adapted from the `moonshot` return as better and blocked by no rule (`docs/materials/2026-12/20261211-review-plan-completeness/20261211-review-plan-completeness-moonshot.md`).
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
- **D11, alternatives not taken.** The rest of the `moonshot` return is material only (`docs/materials/2026-12/20261211-review-plan-completeness/20261211-review-plan-completeness-moonshot.md`):
  - plan-time omission probes;
  - a closure wave;
  - a predicted-footprint diff;
  - adversarial two-phase grading;
  - a four-verdict inventory in the review output.
- **D12, rule triggers.** The new capability rules trigger on any `spec-review` at `review-refine`, the `low`-effort self-review included, not only on a `code-reviewer` pass.
- **D13, a recorded reason does not dispose of an unmet purpose (`q1`, by the user).** A reason recorded in Item 2, `plan.md` or envelope assumptions alone never disposes of an omission whose purpose (D2) is unmet. The omission stays `P2` and stays carried in Item 4 until a task clears it or a D7 record (an answer, a resolution, or a follow-up feedback or draft proposal ID) disposes of it.
  - Disclosure stays separate from authorization, consistent with D4. The draft's "without documented justification" wording is dropped. The feedback path keeps the disposal cheap.
  - A recorded reason still settles an in-intent change whose purpose is met (D5).
