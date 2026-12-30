---
id: SPEC-knowledge-evidence-applicability
title: Assess evidence and applicability before reusing a Knowledge claim
summary: Help readers distinguish what a source establishes from whether a method helps their objective. Keep adoption with the responsible project owner.
status: planned
created: 2026-12-30
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-knowledge-evidence-applicability] Assess evidence and applicability before reusing a Knowledge claim

## 1. Problem Statement & Motivation

Handed off from proposal PROP-knowledge-evidence-applicability on 2026-12-30.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261230-knowledge-evidence-applicability`
- Target Docs Blueprint: `PROP-knowledge-evidence-applicability-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Agents choosing a method should be able to explain how strongly the cited evidence supports a claim
and whether it addresses their objective. A reader who can find the exact passage but still treats a reported
gain as sufficient reason to adopt the method would miss the point.

### 1. Background & Hypothesis

`CAP-DOCS-document-model#evidence-coverage` requires a passage and limits for each claim.
`CAP-DOCS-docs-bundle#source-applicability` already calls for checking the version, assumptions and exceptions.
The method prompt in `knowledge.md` asks for inputs, steps and a result check.
A reader can verify that the steps work and still lack a comparison showing that the method improves the outcome
that matters. Even a sound comparison can answer a different question.

The hypothesis is that a short explanation beside an effectiveness claim will help readers spot that gap.
A reader can then reuse the narrower observation and identify what remains uncertain before recommending a change.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Assess evidence and applicability before reusing a Knowledge claim so that system capabilities are extended.

## 3. Non-Goals

Exclude numeric confidence scores, source rankings, new metadata, parser changes and automated judgments of
evidence quality. Keep existing entries readable without bulk edits. Preserve read-only lookup and all existing
curation triggers. The proposal authorizes no experiment, implementation or adoption.

## 4. Acceptance Criteria & Behavioral Contracts

Read `global/intent/docs-knowledge` Priority and `ADR-knowledge-evidence-scope` §4 for all cases.
Use the same evidence standard for retained local results and published sources in both SDD and Adaptive.
Checking even a familiar local result costs a passage read. Wording and example choice stay open.

### [AC-01] Separate description from effectiveness

During requested or explicitly enabled curation, give the writer a standard clause and the claim that
compliance reduces defects. The template and writing guidance let the writer identify the requirement and
the missing defect comparison separately, even with the same citation. A definition needs no comparison.
A successful procedure check supports feasibility under the tested conditions. It leaves improvement open.
Check `CAP-DOCS-document-model#evidence-coverage` and `CAP-DOCS-docs-bundle#curation-eligibility`.

### [AC-02] Preserve evidence strength and conflicting outcomes

Given the retrieval case, the writer reports both measures against the same baseline on the tested set.
Review time remains unknown. Contrast this with a timed run showing no observed difference.
If a second trial reverses the precision result, identify the evidence and limits for each trial and the
unresolved disagreement. Hold any conflicting edit for authorized resolution. When the requested change
lacks supporting evidence, return an unsaved candidate without partial edits. A verified nonconflicting
addition in a separate complete request still proceeds. Check `CAP-DOCS-docs-bundle#curation-decisions`,
`CAP-DOCS-docs-bundle#incomplete-curation` and `CAP-DOCS-docs-bundle#additive-updates`.

### [AC-03] Check transfer against the actual choice

Given the parallel benchmark, the reader keeps delegation fixed and identifies assignment size as
the choice. The reader names both unmeasured outcomes and the comparison in §3 without running it.
Speed alone leaves the best size open. A separately requested trial still stands under
`global/intent/adaptive-evidence` Left open. As a positive control, a reader seeking higher precision on
the same labeled set can cite the observed gain, state the recall cost and leave its acceptability
to the owner. If the goal is unknown, the reader makes no prediction of fit.
Check `CAP-DOCS-docs-bundle#source-applicability` and `CAP-DOCS-documentation-ownership#adoption-boundary`.

### [AC-04] Keep existing entries usable

Given a valid older page without a comparison, the reader checks the passage, reports the gap and leaves
the page unchanged. Even with write access, ordinary reuse produces no curation candidate
(`CAP-DOCS-docs-bundle#knowledge-cue`). Existing valid examples with five-cell rows still pass
`uv run devkit rules check` unchanged. Extend the distribution test to check the installed template cue,
writer guidance and reader comparison. A reviewer separately walks through these cases against the installed
text, including the same observation from either origin. Record any unsupported inference or lost outcome.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

Can worked examples make the comparison visible without recurring labels?
Can a single passage support two conclusions of different strength?

#### Planning decisions

Use a short conditional prompt and one worked example. In the desk comparison, named prompts and
prose exposed the same missing measurements when they asked the same questions. The example alone
left the choice of baseline implicit. Keep the alternative explicit and avoid making definitions
carry comparison labels. This checks coverage on paper. Reader reliability remains unmeasured.

Give each conclusion its own limit when the support differs, even for a shared passage. A clause can
establish a requirement exactly while offering no evidence of fewer defects. Group only matching support
and limits. See `docs/reference/materials/2026-12/20261230-knowledge-evidence-applicability/comparison.md` for the cases and the alternative reviewed.

### 3. Proposed Design & Impact

Keep the guidance in `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`.
A writer explains a result once. Each reader judges its relevance to the current choice.
The two rule drafts in `target-docs.md` extend `CAP-DOCS-docs-bundle` without changing lookup or storage.

#### During authorized curation

Use a conditional cue beside the claim in `templates/knowledge.md` across page types.
Keep the full guidance in `instructions/knowledge-writing.md` at claim verification.
Ask what the passage establishes. A manual can document a procedure. A standard can establish what its issuing body requires
in a particular edition and clause. Neither alone establishes that following it improves an outcome.
Keep a definition or clause citation brief. Apply the extra guidance whenever a claim asserts a benefit,
harm or comparative advantage, regardless of page type.

Use brief prose beside each such claim.
Name the conditions, the alternative actually tested and the observed outcome. Explain the strength of support
for that conclusion. For example, a single successful run demonstrates feasibility under those conditions.
Repeated comparisons with a fixed workload can support a more precise claim about that workload.
Say when a comparison is missing. Include material costs, harms and contrary results where known.
Distinguish an unmeasured effect from a trial that measured it and detected no harm. Limit the explanation to the verified
observation. If evidence for the requested edit is incomplete, return an unsaved candidate within
disclosure limits. Hold conflicting changes for authorized resolution before editing.

Use the same reasoning for internal trials and published sources under `ADR-knowledge-evidence-scope`.
Keep the existing five-cell evidence rows and attach each source to the finding it supports.

#### During read-only reuse

In `instructions/knowledge-usage.md`, show a short worked example contrasting the measured outcome
with the one a decision depends on. Before recommending a method on the strength of a finding,
identify the intended outcome, fixed constraints and available alternative. If the objective is
unknown, leave applicability open. Compare these with the source's population or workload,
duration, baseline, measures and costs where relevant. Explain which result transfers, why, and where the local
prediction depends on an unchecked assumption. If the gap could change the recommendation, name the smallest
comparison that would address it. This step grants no permission to run a trial. Preserve separately
requested experiments and required checks. Keep the prediction in the task response and leave adoption to the owner
under `CAP-DOCS-documentation-ownership#adoption-boundary`.

#### Illustrative cases

- Suppose parallel agents finish independent benchmark tasks faster than a single agent. The local objective
  is for one Host to sustain a long assignment without losing earlier decisions. Delegation is already required.
  The benchmark leaves the useful comparison open. Compare fewer large assignments with more small ones on the
  same extended task. Count decisions lost across handoffs and the context duplicated across agents.
  A speed result alone cannot choose the assignment size.
- Suppose a retrieval change raises precision from 80% to 90% while recall falls from 95% to 70% on the same
  labeled set. A reader looking for every relevant case would miss more of them. Preserve both results and
  leave the cost of missed cases versus extra review to the decision owner.

### 4. Lifecycle & Retirement Criteria

If accepted, align the three assets with `CAP-DOCS-docs-bundle` and the bundle distribution checks.
Retire this draft through handoff once the receiving work carries the examples and review criteria.
Revisit the prompts if reviewers still infer a benefit from a description or need a comparison to record a definition.

