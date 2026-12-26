---
id: SPEC-decision-lookup-accuracy
title: Keep decision lookup accurate from file to governing rule
summary: Prevent invalid invariant links from granting authority, make ownership discoverable from backlog guidance and check the sources cited by Intent records.
status: in-progress
created: 2026-12-26
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-document-lookup
  - CAP-DLV-backlog-and-milestones
  - CAP-DLV-proposal-planning
  - CAP-GOV-spec-rules
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-decision-lookup-accuracy] Keep decision lookup accurate from file to governing rule

## 1. Problem Statement & Motivation

**Purpose.** Agents editing a feature can find the decisions that govern it without asking the owner again.
An unrelated rule presented as binding, a hidden valid choice or a broken citation would defeat that purpose.

## 2. Defect Characterization

- **Current behavior**. On the source feedback fixtures, strict choice lookup accepts a use case as
  a follower and a capability as a target. In a mixed list it drops the valid choice and reports
  an empty `Applies`. Neither guide has an owner leading to the ownership rules. An ID-free Intent
  record with a broken decision and rule citation passes reference validation.
- **Expected behavior and its basis**. Apply `CAP-DOCS-document-model#followed-invariants` and
  `CAP-DOCS-document-lookup#partial-selection` independently per link. Use capability entrypoints to
  reach `INV-request-ownership` and the configured quick references of `CAP-GOV-spec-rules` for Intent records.
- **Behavior to preserve**. Keep explicit `Applies`, aliases, scope selection, path-based direction
  records and choice-free invariant documents working. Existing choice transfer trials and reference
  rule tests cover these paths but miss malformed typed links and this repository's mappings.
- **Reproduction conditions**. At the handoff revision, run `uv run devkit docs choices --owner <ID> --strict --text`
  and `uv run devkit docs show <ID>` with the lists in `FB-choices-invalid-invariant-links`. Run
  `uv run devkit docs list --file <path> --all-namespaces` on the two source paths in
  `FB-ownership-guides-missing-from-file-lookup`. Run `RULE-document-reference` with the project settings on
  the broken Intent example in `FB-direction-records-references-unchecked` and check the real records too.

## 3. Non-Goals

1. **Scope Excluded**. Leave discovery instructions, handoff, decision authority, explicit adoption
   semantics and reference defaults for other projects unchanged.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Follow valid invariant links independently

- **Given** a capability or a use case with an `invariants` field
- **When** an agent requests the owner's choices
- **Then** only a capability may inherit choices from invariant documents. Invalid entries yield
  `DOCS_CHOICES_INCOMPLETE` with the source, reason and remedy. Strict mode exits 1 on those warnings.
  Valid siblings still contribute their choices. Check the same links with `devkit docs show`.

### [AC-02] Reach ownership rules from both guide paths

- **Given** the source of either the shared backlog instruction or the proposal rejection procedure
- **When** an agent lists its owners by file
- **Then** at least one returned capability follows `INV-request-ownership`, without an ID in the query.

### [AC-03] Detect broken Intent citations in this project

- **Given** both existing Intent records and examples with a missing ADR and a missing rule
- **When** the project checks document references
- **Then** valid records pass and both broken references produce findings. Other projects keep their defaults.

### [AC-04] Preserve independent adoptions

- **Given** a feature with explicit adoption and a capability with an invariant alias or path-only invariant
- **When** an agent selects each owner in strict mode
- **Then** each valid choice appears once, and a followed invariant with no choice gives no warning.

## 5. Source feedback

- `FB-choices-invalid-invariant-links`
- `FB-ownership-guides-missing-from-file-lookup`
- `FB-direction-records-references-unchecked`

