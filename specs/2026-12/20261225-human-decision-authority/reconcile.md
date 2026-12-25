---
reconcile_id: REC-human-decision-authority
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/decisions/2026-12/20261225-human-decision-authority.md
    resolution: modified
formal_docs:
  design: "none: The docs instruction changes judgment without changing Steering discovery, formats or pickup evidence."
  domain: "none: The example infers an end from exclusive ownership and leaves request identity and lifecycle unchanged."
  operations: "none: The example grants no repair rights and adds no incident, command or recovery procedure."
---

# Reconciliation for `SPEC-human-decision-authority`

`CAP-DOCS-documentation-ownership` owns the nine review criteria in the target blueprint.
`ADR-human-decision-authority` now points to their exact rule IDs with the same force.
The rules follow Ownership under §3.1.1 to preserve existing references to §§3.2 and 3.3.
Neither target contained planned rules or a planned document status. The existing entrypoint
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`
at `2cf037d256b5b9c26a695b0784a97aac5c969f72` supplies the corresponding author guidance.

| Instruction | Contract check |
| --- | --- |
| Steering and project grant | AC-01 separates human priorities from background and local discretion from project commitments. |
| Basis at the owner and subject transfer | AC-02 and AC-06 retain the human safeguard, inference and pause versus return distinction wherever the rules reside. |
| Cumulative effects and reversible means | AC-03 preserves direct work even after two approvals of delegation. |
| Conflicting evidence, exception and revision | AC-04 and AC-05 refer the unsupported cost while independent work continues. Only an explicitly lasting choice changes later contracts. |

## Evidence and limits

The baseline in `MAT-authority-cases` found the pause rule through a link but left the different
bases of the confirmation and successor clauses implicit. Both readers distinguished these under
both owners with the delivered guidance and allowed independent work. This comparison concerns
the examples only. It measures neither general reader accuracy nor model behavior.

`CAP-DOCS-document-model` retains its Steering background and discovery contract.
`DESIGN-proposal-handoff` still describes pickup evidence. Comparing with
`CAP-DLV-adaptive-development` confirms the trial's extra resume condition stays outside
`DOMAIN-delivery-relationships`. `CAP-DOCS-documentation-ownership#operational-authority`
still routes repairs to existing owners. The instruction changes no execution role, gate,
user workflow or architecture constraint. No source feedback or agreed work remains deferred.
