---
reconcile_id: REC-knowledge-cli-guidance
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
formal_docs:
  design: "none: The guidance calls existing search, show and resolve operations. The document index and memo format are unchanged."
  domain: "none: Knowledge page, glossary entry, citation and Material identities and relationships stay unchanged."
  operations: "none: The guidance distinguishes an empty result from a failed query without changing diagnostics or recovery actions."
---

# Reconciliation for `SPEC-knowledge-cli-guidance`

## Discovery and permissions

`CAP-DOCS-docs-bundle#knowledge-lookup-guidance` owns the first Knowledge query.
The docs context and shared development context expose the same command. The installed consumer
checks both against the full template. The docs distribution test substitutes a Korean report and
English rewrite and runs the query, compares senses and opens the selected source.

`CAP-HARN-agent-guidance#knowledge-cue` applies in SDD Planning and Adaptive through the common
context. A repository-only search for earlier experiments still uses Knowledge. Direct checks of
current state need no such search. The SDD Scout keeps metadata-only decision discovery and returns
early under `CAP-DLV-delivery-roles#early-scout-evidence`.

The generic Scout's contract belongs to `CAP-DIST-agent-projections#scout-knowledge-discovery`.
The projected prompt test checks unfamiliar terms, patterns, prior observations and experiments
on all three hosts. The project supplies the command when available. Role limits and early return
still apply. `CAP-DIST-essential-bundle#subagents-preset` continues to require no context load.
The global installation test keeps the generic Scout independent of workspace commands.
When lookup is unavailable or remains empty, the generic Scout and docs guidance both direct readers
to report the gap and continue independent work within scope under `CAP-DOCS-docs-bundle#evidence-gaps`.
No change to host settings, eligibility or dependency edges is needed.

## Source verification

`UC-find-the-right-documents` extension 1i and scenario 2b follow the revised lookup order.
The docs reference illustrates the query and joint resolution. The claim's evidence row and
the cited passage at the relevant revision establish support. Resolving two paths alone does not.

`CAP-DOCS-document-lookup#knowledge-reads` clarifies that a Knowledge address protects the
entire resolve call even on failure. The CLI tests cover parent and entry paths, uncited IDs,
partial success and cold, warm, stale and malformed memos. Material-only resolution can still
populate the ordinary memo under `CAP-DOCS-document-model#memo-writes`.
The lookup implementation in `features/documents/usecases/browse.py` and ranking under
`CAP-DOCS-document-search` remain unchanged. No Material was edited.

## Coverage

The eight reviewed spans cover the six guidance bodies and two modeled capability documents.
The modeled early Scout, settled method and direct local checks keep their original read
requirements in `INV-development-context-verification`. The wheel and context tests verify the
installed cues. The model checks read obligations and does not measure whether a reader uses a CLI.

The source changes add no design mechanism, domain state or operational action.
The existing guidance and CLI entrypoints still locate each owner. No planned rule or deferred work
is delivered here.
