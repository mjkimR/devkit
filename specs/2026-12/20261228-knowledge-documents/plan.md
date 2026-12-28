---
id: PLAN-knowledge-documents
spec: SPEC-knowledge-documents
---

# Technical Plan for `SPEC-knowledge-documents`

## 1. Constitution & Invariant Review

- AC-01 follows `ADR-knowledge-entry-references` §4 and `CAP-DOCS-namespaces` §3.3. Keep global identity before selection.
- AC-02 follows `ADR-devkit-deterministic-checks` Decision Outcome and `CAP-DOCS-documentation-ownership#unique-authority`.
  Check script, shape and local links. Review the English and the actual passages separately.
- AC-03 follows `global/intent/documents-in-development` Priority and `ADR-document-system` Parse memo.
  Keep `INV-request-ownership` intact. A deleted declaration needs before-side evidence under
  `CAP-GOV-rule-authoring#exact-construct-evidence`.

No conflict. The accepted ADR already narrows `ADR-rule-references`. The shared kind and feature
owners in `ARCH-05-2-components` stay in place. Output follows `ARCH-08-1-agent-output`.
The multi-query path already supplies a reader for extra queries. Keep that path and its ranking.

## 2. Architecture Overview & Impact

US-1 and US-3 share identity, citation and resolution in the documents feature.
Use `models/ids.py#is_word_led_slug` for names, `models/parse.py#body_references` for prose,
`repositories/index.py#DocumentIndex.lookup` before matching a local key and
`repositories/index.py#DocumentIndex.load` for all views. Keep rule-only splitting for contract evidence.
Add entry parsing separately because rule IDs derive from bold names. Store explicit keys and line ranges.
Use `utils/text.py#foreign_letters` for US-2 script checks and the run index for validation.
The docs bundle owns unseeded templates. No new feature edge or guidance block.
Use the existing exact pair for losses and preserve the current source selection for ordinary checks.
`DESIGN-document-graph-refresh` follows graph.py projection and deletion comparisons.
`CAP-DOCS-documentation-ownership` owns adoption. Neither delivery nor distribution domain state changes.
No operations change to `OPS-search-mode-and-model-routing` because search modes and storage stay intact.
Verify the affected owners and quick reference in `PROP-knowledge-documents-target` during reconciliation.

## 3. Component & Interface Design

```text
Markdown -> Document.entries + Reference.entry -> DocumentIndex -> lookup, evidence, graph, checks
```

`Kind.KNOWLEDGE` carries prefix KN. `Reference.entry_end` gives the exclusive fragment end.
`DocumentIndex.lookup_entry(written)` returns document, entry and optional alias.
The model owns the schema in `PROP-knowledge-documents-target` §1. Lookup owns topic intersection
before paging and argument order. Show owns evidence text in source order. Follow the AC failure contracts.
Use a scoped reader for nested loads so overlay calls cannot generate a memo.

## 4. Storage & State Management

Bump the memo codec in repositories/memo.py and test parity. No authored file migration.
Background and raw materials keep their own paths and exemptions.

## 5. Error Handling & Edge Cases

Check malformed and duplicate keys, reserved paths, detached fixtures, mixed requests, stale and corrupt
memo inputs, provider failure, unsupported evidence and removed targets. Keep diagnostics at the source
except for incoming references to a declaration lost in the selected change.

## 6. Verification & Test Plan

- AC-01 checks namespace selection, pivot examples, alias repairs, output order and ambiguity.
- AC-02 checks both templates, invalid forms, translations and material targets. Review scope against the two revisions.
- AC-03 checks promotion, graph detail, incoming and outgoing references, staged losses, overlays and memo writes.
  At handoff, listing by topic exits 2 for an unknown option and resolving a pivot address reports
  `DOCS_ID_UNRESOLVED`. Repeat with the populated fixture.

Run the task exits, `just lint-check`, `just check`, `just test-affected --base main`, docs E2E,
source rule tests, managed rule tests, sync and rules checks. Recheck changed sources after review.
