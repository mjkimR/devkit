---
id: ADR-knowledge-entry-references
title: Address a glossary entry independently of its display text
summary: "For short external definitions, we resolve an explicit entry key within a knowledge document to keep citations stable across wording changes, accepting reference repairs on promotion."
proposal: SPEC-knowledge-documents
supersedes: [ADR-rule-references]
status: accepted
created_at: 2026-12-28
---

# [ADR-knowledge-entry-references] Address a glossary entry independently of its display text

## 1. Context & Problem Statement

A glossary holds short meanings. A reference to the whole file cannot distinguish them.
The current fragment grammar addresses rules of capabilities and invariant documents.
`ADR-invariant-documents` extended rule ownership. An external definition carries no rule status.

## 2. Decision Drivers

- Keep the same reference through spelling and heading changes.
- Find stale citations with the repository's existing identity and reference checks.
- Avoid maintaining a parallel list of definitions.

## 3. Considered Options

- Page for each term. Document identity suffices but defeats compact topic glossaries.
- Derive a fragment from the heading. A wording correction forces incoming edits.
- Use an explicit entry suffix (selected). Each entry costs one local key.

## 4. Decision Outcome

- Knowledge citations use an explicit key so heading edits preserve references.
  → `CAP-DOCS-document-model` the **Entry extent** draft
- The document remains the reference target and the entry fragment stays distinct from a rule.
  → `CAP-DOCS-document-model` the **Citation offsets** draft
- Entry lookup checks the document first so missing or duplicate identities remain visible.
  → `CAP-DOCS-document-model` the **Entry resolution** draft

Supersedes in part `ADR-rule-references`: the exclusion of knowledge document fragments from prose references in clause 1.

## 5. Consequences

The capability and invariant rule grammar remains in force. Entry keys have no alias.
Promotion requires repairing current citations. Rename fixes preserve the fragment.
The parser, memo, graph, lookup and checks need to agree before authors can rely on entry links.

## 6. Confirmation

Replay the paired pivot example, change a heading and remove a target. Compare fresh and
memoized results, incoming references and the graph change for untouched citing prose.
Review promotion for a single remaining definition.
