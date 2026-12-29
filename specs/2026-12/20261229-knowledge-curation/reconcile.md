---
reconcile_id: REC-knowledge-curation
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
formal_docs:
  design: "none: The instructions consume mounted search and lookup results without changing their ranking, identity derivation or storage."
  domain: "none: The glossary templates and entry-key meaning stay unchanged through display edits and promotion."
  operations: "none: Empty selections and existing lookup failures keep their diagnostics and action owners."
---

# Reconciliation for `SPEC-knowledge-curation`

Both active targets implement the twelve drafts in `PROP-knowledge-curation-target`.
Contract tests required these rules at build time. Neither target retains a planned rule for this change.

## Owners and scope

- `CAP-DOCS-docs-bundle` §3.2 owns the cue and the eight guarantees covering lookup and writing.
  The docs manifest selects the two instructions with core. The docs constitution and the two
  installed instruction sources are the exact new reading starts. The existing Knowledge templates
  and `CAP-DOCS-document-model#knowledge-header` own format. Placement stays in living-spec-writing.
- `CAP-HARN-agent-guidance` §3 owns the four development guarantees. The development constitution
  and reference-first guidance keep optional research distinct from mandatory reading. The Scout
  role reaches usage only after the early evidence exit and within an external assignment.
  `CAP-DLV-delivery-roles` keeps the same authority. `CAP-DLV-deep-research#research-completion`
  and `CAP-DLV-deep-research#no-suggestion` apply unchanged. Adaptive retains verification and
  method discretion without an SDD artifact.
- `UC-find-the-right-documents` extensions 1g and 1i already route choices and symptoms separately.
  `ADR-direct-scout-discovery` §4 and `ADR-knowledge-entry-references` §§4–5 still apply.
  No screen, command, domain term, dependency, architecture boundary or policy changes.
  No additional source feedback, deferred work or decision transfer.

## Source comparison

- Design. The docs bundle supplies examples for the existing `CAP-DOCS-document-search#knowledge-hit-context`
  and `CAP-DOCS-document-lookup#sense-lookup` results. Tests compare exact addresses, order and both senses.
  No search or document feature code changed.
- Domain. The heading and promotion exercises confirm the existing `CAP-DOCS-document-model#entry-extent`
  key. Promotion moves the explanation and repairs the live incoming reference. History and raw
  material remain unchanged.
- Operations. The mounted CLI still distinguishes no matches from missing and duplicate entries under
  `CAP-DOCS-document-lookup#entry-lookup-errors`. A local-only passage calls for a candidate within
  existing authority. No runtime check or operational procedure was added.
- `INV-development-context-verification` keeps the same actions, expectations and delivery. The reviewed
  source inventory now covers 160 passages. Stale cues are exercised separately from the routing model.
  See [verification](materials/verification.md) and the three Scout records for the evidence and limits.

The candidate review excludes tests, generated outputs and neighboring bundle directories outside each
owner. The existing development entrypoints already cover the changed cue and role.
