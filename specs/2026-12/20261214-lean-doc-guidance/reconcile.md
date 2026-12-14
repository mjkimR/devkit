---
reconcile_id: REC-lean-doc-guidance
status: resolved
targets: []
formal_docs:
  design: "none: The docs bundle prompts and examples leave rendering and stored formats unchanged."
  domain: "none: The examples use the existing actor, goal and capability relationships."
  operations: "none: The guidance changes no runtime failure, recovery instruction or permission."
---

# Documentation impact of `SPEC-lean-doc-guidance`

The change covers three authoring instructions, two template prompts and two seed READMEs in the docs bundle.
The receipt updates the five managed digests. No Living Spec file requires a change.

- `CAP-DOCS-docs-bundle` and `ADR-writing-and-terminology-guidance` keep the same instruction roles, template
  sections and project ownership of seeded files. Sync updated no existing seed.
- Under `CAP-DOCS-documentation-ownership`, `living-spec-writing` directs readers to the owner of a guarantee.
  The cache example in `capability-writing` distinguishes a promise from incidental order. Neither moves an
  existing guarantee or changes the fact-type table.
- `ADR-usecases-replace-stories` and `CAP-GOV-spec-rules` retain step-keyed extensions, guarantees and
  reciprocal links. `usecase-writing` groups examples only for the same result and next action. Each covered
  key remains visible. The project use case and capability READMEs already describe these relationships.
  The minimal guarantee prompt keeps verified failure effects. A code such as `BUSY` or `DENIED` alone
  gives no evidence that the operation rolled back.
- `ARCH-08-2-resource-taxonomy` retains on-demand instructions. The source changes introduce no package edge,
  data format, domain identity, operational procedure or user-facing workflow.

No planned rule was implemented. The agreed work leaves no deferred item or linked source feedback.
