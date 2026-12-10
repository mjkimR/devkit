---
id: SPEC-living-spec-replan-rules
title: Living Spec states the re-plan loop reset and the moonshot adopted count
status: in-progress
created: 2026-12-10
summary: Add to the Living Spec the review-loop re-plan reset and the moonshot adopted-count wording that the landed spec bundle guidance already states.
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-proposal-planning]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-living-spec-replan-rules] Living Spec states the re-plan loop reset and the moonshot adopted count

## 1. Problem Statement & Motivation

The spec bundle guidance gained two rules that the Living Spec does not yet state. The `spec` skill's
`references/review-loop.md` says a re-plan the Host orders after the review criteria changed starts a fresh loop at
round 1, with the recovery and fold rules unchanged. Its `references/planning.md` defines the moonshot record's
`<k>` as every adopted divergence, Planning decisions included, written `<direct>+pending` while raised ones are open.
`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` and
`CAP-DLV-proposal-planning#moonshot-record` are canonical for this behavior and must restate it.

## 2. User Stories

- **US-1**: As an agent reading the Living Spec, I want the review-loop rule to say how a re-plan under changed
  review criteria counts its rounds, so that I do not place its first round past the cap.
- **US-2**: As an agent writing a moonshot material, I want the Living Spec to define the adopted count `<k>` as the
  guidance does, so that the record and the contract agree.

## 3. Non-Goals

1. **Scope Excluded**: production code, tests and the bundle guidance text (it already states both rules); any other
   Living Spec rule.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The review-loop rule states the re-plan reset
- **Given** `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`
- **When** `uv run devkit docs show 'CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor'` runs
- **Then** its rule text states that a re-plan the Host orders after the review criteria changed starts a fresh loop
  at round 1 with the recovery and fold rules unchanged, and `uv run devkit rules check` exits 0

### [AC-02] The moonshot record defines the adopted count
- **Given** `CAP-DLV-proposal-planning#moonshot-record`
- **When** `uv run devkit docs show 'CAP-DLV-proposal-planning#moonshot-record'` runs
- **Then** its rule text defines `<k>` as every adopted divergence, Planning decisions included, written
  `<direct>+pending` while raised ones are open, and `uv run devkit rules check` exits 0

## 5. Assumptions

- The Host's intent names the re-plan trigger "after the acceptance criteria change"; the landed guidance and its
  source feedback (`FB-review-loop-count-after-criteria-change`) name the review criteria the reviewers apply. The
  rule uses the guidance's wording "review criteria" so the Living Spec does not contradict the guidance it restates.
