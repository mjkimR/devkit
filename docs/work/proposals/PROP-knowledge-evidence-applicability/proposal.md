---
id: PROP-knowledge-evidence-applicability
title: Assess evidence and applicability before reusing a Knowledge claim
summary: "Help readers distinguish what a source establishes from whether a method helps their objective. Keep adoption with the responsible project owner."
status: reviewing
created_at: 2026-12-30
target_area: behavior/capabilities/documents/
priority: high
size: S
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/knowledge.md
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-writing.md
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md
    - docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    - packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py
  excludes:
    - docs/reference/knowledge/
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-knowledge-evidence-applicability] Assess evidence and applicability before reusing a Knowledge claim

**Purpose.** Agents choosing a method should be able to explain how strongly the cited evidence supports a claim
and whether it addresses their objective. A reader who can find the exact passage but still treats a reported
gain as sufficient reason to adopt the method would miss the point.

## 1. Background & Hypothesis

`CAP-DOCS-document-model#evidence-coverage` requires a passage and limits for each claim.
`CAP-DOCS-docs-bundle#source-applicability` already calls for checking the version, assumptions and exceptions.
The method prompt in `knowledge.md` asks for inputs, steps and a result check.
A reader can verify that the steps work and still lack a comparison showing that the method improves the outcome
that matters. Even a sound comparison can answer a different question.

The hypothesis is that a short explanation beside an effectiveness claim will help readers spot that gap.
A reader can then reuse the narrower observation and identify what remains uncertain before recommending a change.

## 2. Technical Spike Questions

- Can readers identify the comparison and its limits as reliably from a worked example as from named prompts?
  Try both on the cases below before adding recurring labels.
- When two claims cite the same passage but differ in strength, can readers tell which conclusion each limit
  qualifies? If they cannot, separate the explanations even when the source is shared.

## 3. Proposed Design & Impact

The proposed changes belong in the source bundle under `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`.
The following choices remain open for review.

### During authorized curation

In `templates/knowledge.md` and `instructions/knowledge-writing.md`, prompt the writer to identify what the
passage establishes. A manual can document a procedure. A standard can establish what its issuing body requires
in a particular edition and clause. Neither alone establishes that following it improves an outcome.
Keep a definition or clause citation brief. Apply the extra guidance whenever a claim asserts a benefit,
harm or comparative advantage, regardless of page type.

Use a sentence or two beside each such claim, sharing prose only where the support and limits coincide.
Name the conditions, the alternative actually tested and the observed outcome. Explain the strength of support
for that conclusion. For example, a single successful run demonstrates feasibility under those conditions.
Repeated comparisons with a fixed workload can support a more precise claim about that workload.
Say when a comparison is missing. Include material costs, harms and contrary results where known.
Distinguish an unmeasured effect from a measured absence of harm. Narrow an unsupported claim to the verified
observation and leave open questions visible.

Use the same reasoning for internal trials and published sources under `ADR-knowledge-evidence-scope`.
Keep the existing five-cell evidence rows and attach each source to the finding it supports.

### During read-only reuse

In `instructions/knowledge-usage.md`, ask the reader to state the intended outcome, fixed constraints and
available alternative before recommending a method. Compare these with the source's population or workload,
duration, baseline, measures and costs where relevant. Explain which result transfers, why, and where the local
prediction depends on an unchecked assumption. If the gap could change the recommendation, name the smallest
comparison that would address it. Keep the prediction in the task response and leave adoption to the owner
under `CAP-DOCS-documentation-ownership#adoption-boundary`.

### Illustrative cases

- Suppose parallel agents finish independent benchmark tasks faster than a single agent. The local objective
  is for one Host to sustain a long assignment without losing earlier decisions. Delegation is already required.
  The benchmark leaves the useful comparison open. Compare fewer large assignments with more small ones on the
  same extended task. Count decisions lost across handoffs and the context duplicated across agents.
  A speed result alone cannot choose the assignment size.
- Suppose a retrieval change raises precision from 80% to 90% while recall falls from 95% to 70% on the same
  labeled set. A reader looking for every relevant case would miss more of them. Preserve both results and
  leave the cost of missed cases versus extra review to the decision owner.

## Non-Goals

Exclude numeric confidence scores, source rankings, new metadata, parser changes and automated judgments of
evidence quality. Keep existing entries readable without bulk edits. Preserve read-only lookup and all existing
curation triggers. The proposal authorizes no experiment, implementation or adoption.

## 4. Lifecycle & Retirement Criteria

If accepted, align the three assets with `CAP-DOCS-docs-bundle` and the bundle distribution checks.
Retire this draft through handoff once the receiving work carries the examples and review criteria.
Revisit the prompts if reviewers still infer a benefit from a description or need a comparison to record a definition.

## Acceptance Criteria

### [AC-01] Separate description from effectiveness

Given a standard clause and a claim that compliance reduces defects, a reviewer following the template can
cite the requirement alone and identify the missing defect comparison. A definition needs no effectiveness fields.

### [AC-02] Preserve evidence strength and conflicting outcomes

Given the retrieval example, the writer records both measures against the same baseline and limits the result
to the tested set. Given a second trial with the opposite precision result, the writer identifies both trials
and the unresolved difference. If review time was never measured, the writer marks its cost unknown.

### [AC-03] Check transfer against the actual choice

Given the parallel benchmark, the reader preserves delegation, identifies assignment size as the choice,
and names both lost decisions and duplicated context as unmeasured outcomes. The reader draws no conclusion
about the best size from the speed result.

### [AC-04] Keep existing entries usable

Given a valid older page with no comparison, the reader checks the passage, states any remaining gap and
leaves the page unchanged. The distribution test verifies that the installed assets contain the prompts.
Existing valid examples still pass `uv run devkit rules check` unchanged. A reviewer checks the reasoning in
the first three scenarios separately from those automated checks.
