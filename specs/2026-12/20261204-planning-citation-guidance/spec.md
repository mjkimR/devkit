---
id: SPEC-planning-citation-guidance
title: Planning guidance for decisions no question carried and citations of a dependency still in Planning
summary: Align planning.md with worker-records for a Decision needed finding settled without a worker question, and allow citing a dependency proposal still in Planning by ID plus description (FB-decision-needed-finding-answer-has-no-envelope, FB-sibling-padr-citation-in-parallel-planning).
status: in-progress
created: 2026-12-04
related_capabilities:
  - CAP-DLV-delivery-roles
  - CAP-DLV-workflow-envelopes
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-planning-citation-guidance] Planning guidance for decisions no question carried and citations of a dependency still in Planning

## 1. Problem Statement & Motivation

Two Planning instructions of the `spec` bundle disagree with the records and references a Planning run can write.

- **Decision on a finding.** The Planning reference (`skills/spec/references/planning.md` step 2 and its
  `challenger` reverify bullet in step 3) speaks of an *answer* settling a `Decision needed:` finding. When no worker
  question carried that finding, `devkit workflow envelope answer` has nothing to answer
  (`ENVELOPE_REFERENCE_INVALID`), and `worker-records.md` §2 already says direction that answers no recorded question
  goes into the documents and the next worker summary without an `answer` envelope. A Planning run following step 2
  looks for a record form that does not exist.
- **Citation of a dependency still in Planning.** `CAP-DLV-delivery-roles` forbids a worker to hide missing IDs in
  prose and sends it back to the Host to refresh the branch. When the decision exists only as a PADR on a
  `depends_on` proposal's own `plan-<slug>` branch, a refresh from the base cannot bring it, and a code-span citation
  of the PADR fails `RULE-document-reference`.

The user settled both directions: record the decision through the resolving `reverify` summary and the next worker
summary, and cite such a dependency by its proposal ID plus a short description until it hands off.

### 1.1 Assumptions

- `CAP-DLV-workflow-envelopes` §1.1 already states the general rule for direction that answers no recorded question;
  the finding case is added there as one sentence so the contract names it. The citation exception goes into the
  worker-dependency paragraph of `CAP-DLV-delivery-roles` §4.1.2, which owns the "hides missing IDs in prose" rule.
  `CAP-DLV-proposal-planning` restates no citation rule and is unchanged.
- The rewrite of the citation at handoff is the existing rewrite of the proposal ID to the spec ID in sibling drafts
  and, for a stale reference, `devkit rules fix` (`CAP-DLV-proposal-handoff`); no new mechanism is needed.

## 2. User Stories

- **US-1**: As a Planning run folding the user's decision on a `Decision needed:` finding no question carried, I want
  the Planning reference to name where the decision is recorded, so that I do not look for an `answer` envelope that
  cannot be written.
- **US-2**: As a Planning run whose `depends_on` proposal is still in its own Planning, I want a sanctioned way to cite
  its decision, so that I neither stop for a refresh that cannot help nor break `RULE-document-reference`.

## 3. Non-Goals

1. **Scope Excluded**: requiring Planning to raise every `Decision needed:` finding as a worker question (rejected by
   the user).
2. **Scope Excluded**: a new rule mechanism or any change to `RULE-document-reference`, such as accepting a PADR of a
   listed `depends_on` proposal (rejected by the user).
3. **Scope Excluded**: changes to `devkit workflow envelope answer` or the envelope schema.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A decision on a finding no question carried has no answer envelope
- **Given** the shipped `skills/spec/references/planning.md`
- **When** step 2 is read
- **Then** one list item states that when the user settles a `Decision needed:` finding no worker question carried,
  no `answer` envelope is written, and the decision is named in the summary of the `reverify` that resolves the
  finding and in the next `worker` summary
- **And** the step 3 `challenger` bullet points to step 2 for a finding settled by an answer or by such a decision.

### [AC-02] A dependency still in Planning is cited by proposal ID plus description
- **Given** the shipped `skills/spec/references/planning.md`
- **When** step 3 is read
- **Then** one list item states that a decision existing only as a PADR on a `depends_on` proposal's own
  `plan-<slug>` branch is cited by that proposal's ID with a short description of the decision, not by the PADR ID,
  until that proposal hands off, and that its handoff rewrites the proposal ID to the spec ID
- **And** the reference's opening paragraph keeps a missing document ID a problem for the Host to refresh the branch
  except for that case.

### [AC-03] The contracts state both rules
- **Given** `CAP-DLV-delivery-roles` and `CAP-DLV-workflow-envelopes`
- **When** `uv run devkit rules check --ci --base c4f84c8f9` runs on the change
- **Then** it exits 0, `CAP-DLV-delivery-roles` states the citation exception beside the "hides missing IDs in prose"
  rule, and `CAP-DLV-workflow-envelopes` §1.1 names the finding decision as direction without an `answer` envelope.

### [AC-04] The managed copies and guidance tests follow
- **Given** the bundle source edits
- **When** `uv run devkit sync --check` and
  `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py` run
- **Then** both exit 0.

## 5. Source feedback

- `FB-decision-needed-finding-answer-has-no-envelope` (Change A): resolved by AC-01 and AC-03.
- `FB-sibling-padr-citation-in-parallel-planning` (Change B): resolved by AC-02 and AC-03.
