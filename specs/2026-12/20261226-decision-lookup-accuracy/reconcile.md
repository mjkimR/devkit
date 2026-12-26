---
reconcile_id: REC-decision-lookup-accuracy
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-choice-identity/design.md
    resolution: modified
related_designs: [DESIGN-choice-identity]
formal_docs:
  domain: "none: Choice passage identity, subject keys and request ownership states are unchanged."
  operations: "none: The existing incomplete choices advisory and reference findings keep the same repair actions."
---

# [REC-decision-lookup-accuracy] Verify decision lookup

## Contract and evidence

- `DESIGN-choice-identity` describes how the choice reader separates invalid links from usable
  adoptions. The repository, model and service in the design's three entrypoints implement it.
  Strict CLI tests compare indexed links with `docs show` and preserve path-only records.
  `CAP-DOCS-document-model#followed-invariants` and `CAP-DOCS-document-lookup#partial-selection`
  already require this behavior. The lookup use case and advisory interface stay unchanged.
- `CAP-DLV-backlog-and-milestones` owns the shared backlog source and `CAP-DLV-proposal-planning`
  owns the rejection procedure. Both exact file queries find the intended capability. Both
  capabilities follow `INV-request-ownership`. The changes add entrypoints only.
- The repository opts its Intent records into the existing quick reference check of
  `CAP-GOV-spec-rules`. Both real records pass. The fixture reports a missing ADR and a missing
  rule only with the project settings. The affected-test selector finds both config readers.
- No target delivers a planned rule. The change leaves passage identity, request state,
  component boundaries and repair actions intact. No model, migration or new decision is required.

## Source feedback

`FB-choices-invalid-invariant-links`, `FB-ownership-guides-missing-from-file-lookup` and
`FB-direction-records-references-unchecked` were promoted before Development.
Their dispositions stand. No work from these criteria remains deferred.
