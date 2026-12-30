---
id: SPEC-knowledge-evidence-applicability
title: Assess evidence and applicability before reusing a Knowledge claim
summary: Help readers distinguish what a source establishes from whether a method helps their objective. Keep adoption with the responsible project owner.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-docs-bundle]
related_usecases: []
workflow: sdd-spec-feature
---


# [SPEC-knowledge-evidence-applicability] Assess evidence and applicability before reusing a Knowledge claim

## 1. Problem Statement & Motivation

Handed off from proposal PROP-knowledge-evidence-applicability on 2026-12-30.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261230-knowledge-evidence-applicability`
- Target Docs Blueprint: `PROP-knowledge-evidence-applicability-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Agents choosing a method should be able to explain how strongly the cited evidence supports a claim
and whether it addresses their objective. A reader who can find the exact passage but still treats a reported
gain as sufficient reason to adopt the method would miss the point.

### Evidence gap

`CAP-DOCS-document-model#evidence-coverage` requires a passage and limits for each claim.
`CAP-DOCS-docs-bundle#source-applicability` already calls for checking the version, assumptions and exceptions.
The method prompt in `knowledge.md` asks for inputs, steps and a result check.
A reader can verify that the steps work and still lack a comparison showing that the method improves the outcome
that matters. Even a sound comparison can answer a different question.

The hypothesis is that a short explanation beside an effectiveness claim will help readers spot that gap.
A reader can then reuse the narrower observation and identify what remains uncertain before recommending a change.

## 2. User Stories

- **US-1** As a curator, I want to explain what each passage supports so a precise requirement can stand even when its benefit is unknown.
- **US-2** As a reader, I want to check a result against my actual alternatives so I can recommend a method only as far as the evidence allows.

## 3. Non-Goals

**Scope Excluded** covers numeric scores, source rankings, automated judgments, metadata or parser changes,
bulk edits, new curation triggers, running experiments and deciding adoption.

## 4. Acceptance Criteria & Behavioral Contracts

For all scenarios, read `global/intent/docs-knowledge` Priority and `ADR-knowledge-evidence-scope` §4.
Apply the same passage check to retained local results and published sources in both SDD and Adaptive,
even at the cost of rereading a familiar result. Wording and example choice stay open.

### [AC-01] Separate description from effectiveness

**Given** a clause requiring a check, a claim that compliance reduces defects and one successful run,
**When** a writer follows the installed template and writing instruction during requested or explicitly enabled curation,
**Then** the clause establishes the requirement, the run establishes feasibility under its conditions and
neither supplies defect counts with and without the check. A definition needs no comparison.
Keep separate limits even for conclusions citing the same passage.

### [AC-02] Preserve evidence strength and conflicting outcomes

**Given** a comparison on one labeled set with precision rising from 80% to 90% and recall falling from 95% to 70%,
**When** a writer assesses the requested claim,
**Then** preserve both changes against the same baseline. Untimed review leaves time unknown, distinct from
a timed comparison detecting no difference. If another trial reverses the precision result, report the evidence
and limits for each trial and the unresolved disagreement. Hold conflicting edits for authorized resolution.
For incomplete support return one unsaved candidate within disclosure limits and make zero partial edits.
Save and report a verified nonconflicting addition in a separate complete request without further approval.

### [AC-03] Check transfer against the actual choice

**Given** faster completion by parallel agents than one agent on independent tasks and a Host required to delegate
while retaining decisions throughout a long assignment,
**When** the reader assesses assignment size,
**Then** speed alone cannot choose it. Name a comparison of fewer large assignments with more small ones on the
same extended task, measuring lost decisions and duplicated context. Run no trial on that authority.
Separately requested experiments and required tests stand under `global/intent/adaptive-evidence` Left open.
For a reader seeking precision on the same labeled set in AC-02, cite the gain and recall cost and leave
acceptability to the owner. With no known goal, make no prediction of fit.

### [AC-04] Keep existing entries usable

**Given** a valid older page with five-cell evidence rows and no comparison,
**When** a reader with write access reuses it without a curation trigger,
**Then** check the passage, report the gap, make zero edits and offer zero candidates.
Existing examples pass `uv run devkit rules check` unchanged. Verify the installed template, writer guidance and
reader comparison in the distribution test. A reviewer separately checks all four cases on installed text,
including the same observation from each origin, and records unsupported inferences or lost outcomes.

### [AC-05] Distinguish a changed passage from a changed model

**Given** the user's verification instruction in this task and `CAP-DOCS-invariant-models#inputs`,
**When** a maintainer reviews a changed passage in the context inventory,
**Then** the support module directs them to review the mapping, update affected hashes and run both source
and installed wheel checks. Wording alone with unchanged inputs and modeled behavior requires zero TLC runs.
A change in either requires a rerun, with any changed behavior reflected in the model first.
Verify the module docstring against the input contract and check that no executable statement changes.
