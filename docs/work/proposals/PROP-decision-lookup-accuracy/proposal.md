---
id: PROP-decision-lookup-accuracy
title: "Keep decision lookup accurate from file to governing rule"
summary: "Prevent invalid invariant links from granting authority, make ownership discoverable from backlog guidance and check the sources cited by Intent records."
status: draft
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-decision-discovery
task_kind: bugfix
planning_effort: medium
dev_effort: medium
---

# [PROP-decision-lookup-accuracy] Keep decision lookup accurate from file to governing rule

## Request

Make the decision lookup in `PROP-decision-discovery` reliable when an agent starts with a file or edits a capability during a rule transfer.

- In `devkit docs choices`, follow `invariants` only from a capability to an invariant document. Report an invalid follower or target with `DOCS_CHOICES_INCOMPLETE`. A mixed list must keep valid choices and identify each invalid entry. Compare the results with `devkit docs show`.
- Starting from the source paths of `shared-backlog.md` and `proposal-rejection.md`, make `devkit docs list --file` lead to the capabilities that follow `INV-request-ownership`. Verify both paths without supplying the invariant ID.
- Check ADR and rule citations in this project's Intent records. Try the existing quick reference configuration for `docs/direction/intents/**/*.md` first. Verify both real records and examples with missing citations.

Keep the scope local to these lookup and validation gaps. The discovery procedure and the transfer of readings to developers stay with `PROP-decision-discovery` and `PROP-decision-handoff`.

## Rationale

An agent can accept an unrelated rule as binding or overlook an existing decision before asking a person. A strict lookup should expose incomplete evidence while preserving the parts an agent can use. These corrections leave decision authority unchanged.

## Source feedback

- `FB-choices-invalid-invariant-links`
- `FB-ownership-guides-missing-from-file-lookup`
- `FB-direction-records-references-unchecked`
