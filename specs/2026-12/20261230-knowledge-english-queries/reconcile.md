---
reconcile_id: REC-knowledge-english-queries
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/direction/intents/search/english-search.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261230-knowledge-english-queries.md
    resolution: modified
formal_docs:
  design: "none: Guidance supplies existing docs search arguments. No ranking, expansion or storage mechanism changed."
  domain: "none: The query example introduces no new concept, identity or lifecycle."
  operations: "none: Lookup failure and source verification routes in knowledge-usage retain their existing actions."
---

# Knowledge discovery guidance

## Contract and evidence

- `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` owns the search pattern.
  The docs and development contexts, the projected Scout and the document enrichment reference
  supply the two English inputs. The installed `knowledge-usage` instruction covers English reports,
  preserving the question, disclosure limits and optional exact fragments.
- `CAP-HARN-agent-guidance#knowledge-cue` and `CAP-DIST-agent-projections#scout-knowledge-discovery`
  already delegate the pattern to that rule. The harness summary now names the pair.
  The SDD Scout keeps the early return. Project decisions still use metadata.
- `global/intent/english-search` records the owner's revised Knowledge default and the remaining
  option for other searches. `ADR-knowledge-english-queries` explains the independent rank contributions.
  `UC-find-the-right-documents` extension 1i and scenario 2b agree with the docs command reference.
  No target has a planned rule or document delivered by this change.
- At 3fde03d the sprite example supplied one English query and the Korean report.
  At a2f4b09 it supplies two English queries and no verbatim report.
  The installed distribution test confirms two votes for that pair and three with the optional fragment.
  These counts do not measure retrieval quality.

## Other responsibilities

At a2f4b09 only the agent's choice of existing search inputs changes. The bundle sources leave search
execution and stored data untouched. The term and address model, evidence checks and remedies for
missing sources are unchanged. No design, domain, operations or architecture update is needed.
The reviewed context spans include the two capability files and five guidance assets.
Read triggers and actor permissions remain fixed in `INV-development-context-verification`.
The wheel check and 85 model runs passed. The CLI and bundle entrypoints still locate their owners.
