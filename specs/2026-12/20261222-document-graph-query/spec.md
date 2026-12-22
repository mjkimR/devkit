---
id: SPEC-document-graph-query
title: Query document relationships with read-only Cypher
summary: "Agents trace bounded paths through indexed documents and inspect the Markdown citations behind each result."
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-HARN-command-mount]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-document-graph-query] Query document relationships with read-only Cypher

## 1. Problem Statement & Motivation

Which documents merit review when `CAP-DOCS-document-model#outcome-traces` changes?
Joining two `docs refs` listings loses the individual locations recorded by the index.
Follow `ADR-document-graph-projection` and the blueprint `PROP-document-graph-query-target`.

## 2. User Stories

- **US-1**. As an agent following `UC-find-the-right-documents` steps 3–5, I want to follow
  a citation to the passage that explains why a document matters and distinguish explicit prerequisites.
- **US-2**. As a developer, I want to discover the query schema and ask bounded questions
  using typed parameters without changing the workspace or requiring an engine for everyday lookups.

## 3. Non-Goals

**Scope Excluded**. Persistent or incremental indexing, Git refresh, services, GraphQL, inferred relationships,
code analysis, UX content graphs, viewer changes and new cross-feature dependencies.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve indexed identity

- **Given** duplicate references, aliases, colliding IDs and aliases across namespaces, missing targets and invalid fragments
- **When** projecting the index once with current documents in all namespaces or selecting history or a namespace
- **Then** resolve globally before filtering, drop filtered endpoints, retain one edge per selected occurrence and distinguish missing or ambiguous documents from rule errors on a unique document.

### [AC-02] Preserve declared meanings

- **Given** milestone and Unit anchors, body mentions, provenance and an ADR and PADR replacing the same ADR
- **When** comparing full sets with history in both directions
- **Then** REFERENCES plus explicit DEPENDS_ON totals match ordinary refs per partner. Exclude aliases as edges and Unit provenance. SUPERSEDES matches all outgoing entries with scope and statement and matches incoming superseders counting each ADR source once. Mark proposed replacements separately.

### [AC-03] Review directed paths

- **Given** a rule seed, a cycle and two routes to one document
- **When** asking for incoming or outgoing paths up to depth 3
- **Then** apply `CAP-DOCS-document-lookup#rule-refs` on hop one, join by document later, keep authored direction and both routes, stop after a revisit and sort by length then hop keys. Show each grouped hop once with its handle, both rule fragments, unresolved reasons and count. Mark incomplete results.

### [AC-04] Expand a hop

- **Given** repeated mentions on one line and an oversized occurrence
- **When** paging detail
- **Then** return every occurrence once in source order with written ID, field, workspace path, line, column and character span. Advance over an oversized item with an explicit omission and recoverable locator. Refuse stale evidence or view with exit 2 and a traversal remedy.

### [AC-05] Query safely

- **Given** the graph schema and a JSON parameter object
- **When** executing one supported read-only Cypher statement
- **Then** return requested scalar columns with multiplicity, optional nulls, ordering, DISTINCT and LIMIT as requested. Include the three-hop matches of `MAT-document-graph-engines` and exclude a fourth hop. Reject unsafe syntax, unmatched parameters, invalid ranges, excess input or aggregate depth before execution with exit 2 and no side effects.

### [AC-06] Isolate the optional engine

- **Given** Python 3.12 on macOS and Linux with a compatible SQLite and the graph extra
- **When** loading a private projection and querying after the writer closes
- **Then** use read-only storage, bound time independently of output, release on interruption or timeout with exit 2 and no partial result, and mark complete-record truncation on row or byte overflow with exit 0. Without a compatible engine, query exits 2 with an installation remedy while schema, paths, detail and ordinary commands still work.

## 5. Security

Reject mutation, procedures, extension loading, file or network access and multiple statements.
Bind values separately. No database or engine row identifier survives an invocation.
