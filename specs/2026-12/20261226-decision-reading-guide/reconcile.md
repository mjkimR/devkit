---
reconcile_id: REC-decision-reading-guide
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/README.md
    resolution: modified
  - file: docs/work/roadmap/README.md
    resolution: modified
formal_docs:
  design: "none: ChoiceReader and docs_layout retain their algorithms, formats and identity rules."
  domain: "none: the examples preserve the existing ownership and delegation scopes."
  operations: "none: the upgrade guide applies existing relocation and collision recovery steps."
---

# [REC-decision-reading-guide] Reconciliation for `SPEC-decision-reading-guide`

- `CAP-DOCS-document-model#steering-documents` keeps its ID. The background validator checks
  the same locations and limits. Its messages, rule guides and UX guidance identify background
  files consistently. The docs seed and document model preserve the project read defined by
  `CAP-HARN-agent-guidance#project-reading-scope`.
- The Host assigned the `DOCS_DOCUMENT_INVALID` row for the companion scan repair in this file.
  That worker reported nine passing scan tests at d8454ceb262e961161788dac9d34ca32eed614c9.
  The Host plans to land that repair first and check the combined head. This branch alone cannot verify it.
- `CAP-HARN-agent-guidance` §4.4 lists the link-based commands of spec-specify, spec-plan
  and spec-sync. The development context and docs package README apply
  `CAP-DOCS-document-lookup` §3.11. The integration fixture checks the current adoption
  required for a local restriction, including the planned intermediary case. The legacy reader,
  output schema and `DESIGN-choice-identity` stay unchanged.
- The documentation guide traces the two delegation modes to their original decisions.
  No project Steering topic or delegation invariant was invented. The roadmap guide separates
  membership and pickup history under `INV-request-ownership#origin-is-history`.
  The upgrade map matches all 14 prefixes and both nested archive routes in
  `devkit_dist.base.docs_layout`. These examples change no use case, architecture,
  glossary definition or operations responsibility.

No planned rule was delivered. No code entrypoint changed for these wording repairs.
