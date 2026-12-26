---
id: PROP-decision-lookup-accuracy
title: "Keep decision lookup accurate from file to governing rule"
summary: "Prevent invalid invariant links from granting authority, make ownership discoverable from backlog guidance and check the sources cited by Intent records."
status: accepted
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-decision-discovery
task_kind: bugfix
planning_effort: medium
dev_effort: medium
---

# [PROP-decision-lookup-accuracy] Keep decision lookup accurate from file to governing rule

**Purpose.** Agents editing a feature can find the decisions that govern it without asking the owner again.
An unrelated rule presented as binding, a hidden valid choice or a broken citation would defeat that purpose.

## Request

Make the decision lookup in `PROP-decision-discovery` reliable when an agent starts with a file or edits a capability during a rule transfer.

- In `devkit docs choices`, follow `invariants` only from a capability to an invariant document. Report an invalid follower or target with `DOCS_CHOICES_INCOMPLETE`. A mixed list must keep valid choices and identify each invalid entry. Compare the results with `devkit docs show`.
- Starting from the source paths of `shared-backlog.md` and `proposal-rejection.md`, make `devkit docs list --file` lead to the capabilities that follow `INV-request-ownership`. Verify both paths without supplying the invariant ID.
- Check ADR and rule citations in this project's Intent records. Try the existing quick reference configuration for `docs/direction/intents/**/*.md` first. Verify both real records and examples with missing citations.

Keep the scope local to these lookup and validation gaps. The discovery procedure and the transfer of readings to developers stay with `PROP-decision-discovery` and `PROP-decision-handoff`.

## Rationale

An agent can accept an unrelated rule as binding or overlook an existing decision before asking a person. A strict lookup should expose incomplete evidence while preserving the parts an agent can use. These corrections leave decision authority unchanged.

## Acceptance Criteria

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

## Source feedback

- `FB-choices-invalid-invariant-links`
- `FB-ownership-guides-missing-from-file-lookup`
- `FB-direction-records-references-unchecked`
