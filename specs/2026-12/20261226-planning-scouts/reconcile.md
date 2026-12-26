---
reconcile_id: REC-planning-scouts
status: pending
targets: []
formal_docs:
  design: "none: The trial files are Unit evidence only. No workflow parser, envelope format or lookup implementation changed."
  domain: "none: The comparison gave the Scout no new authority and changed no Planning role, request state or ownership."
  operations: "none: The trial used existing failed read and stale result handling. It added no runtime checks or recovery paths."
---

# Reconciliation for `SPEC-planning-scouts`

No Living Spec change. I compared the Unit range from `62d3be7d35bc37dba22d4cf27902f06a2e745563`
with the adoption condition in `SPEC-planning-scouts` §6. The [paired results](evidence.md)
show that all four pairs missed at least one AC-02 threshold. Five repairs still rejected both
protected cases. The counterexample question stays in the [trial record](fixtures.json).

The drafts in `PROP-planning-scouts-target` required a verified win. None took effect or remains
as deferred work. The Planning reference and Scout role still follow ordinary discovery,
evidence and challenge under `CAP-DLV-proposal-planning` and `CAP-DLV-delivery-roles`.
The pinned comparison used direct Planning and establishes no coordinator or depth policy.
`CAP-HARN-agent-guidance`, `CAP-DLV-adaptive-development` and `CAP-DIST-essential-bundle`
still govern the fixture cases. The CLI, packages, agent instructions and tests have no changes.
There are no linked source feedback items.

## Evidence ownership

- Design. The Unit holds disposable examples and aggregate measurements from `MAT-planning-scouts-trial`.
  No code loads them. `CAP-DLV-workflow-envelopes` still owns every workflow record.
- Domain. The Host retained the decision and the Scout reported evidence. The trial ended at verification.
  `INV-request-ownership` and the role definitions in `CAP-DLV-delivery-roles` still apply.
- Operations. The AC-03 probes exercised scoped misses and gaps under `ADR-decision-discovery` §4.
  The Scout return contract and the existing delegation checks still exclude stale and unreadable evidence.
