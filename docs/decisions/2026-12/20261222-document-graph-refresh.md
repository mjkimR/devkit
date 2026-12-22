---
id: ADR-document-graph-refresh
title: Reuse citation edges across verified Git snapshots
summary: For reviewing document changes, we reuse projection records against fresh Markdown indexes to expose changes in untouched sources, accepting a full input read on both sides.
proposal: SPEC-document-graph-refresh
status: accepted
created_at: 2026-12-22
---

# [ADR-document-graph-refresh] Reuse citation edges across verified Git snapshots

Superseded in part by `ADR-recompute-document-graph-comparisons`: every decision it holds, namely the reused HEAD baseline, its publication by explicit refresh, the incremental verification, the fresh index per comparison and the effect of a changed target on untouched files.

## 1. Context & Problem Statement

A citation can break when another file changes. A stored graph alone cannot tell whether a target
still exists. `ADR-document-graph-projection` requires identity from the index on every invocation.

## 2. Decision Drivers

- Preserve the same resolver for interactive queries and change review.
- Reuse unaffected work without recording uncommitted passages.
- Let a reviewer reproduce the staged result independently of working edits.

## 3. Considered Options

- **Project both sides from scratch** provides the verification oracle but repeats all edge extraction.
- **Retain a mutable graph per input** saves repeated work on edited files at the cost of managing
  partially staged and unpublished content across commands.
- **Reuse a verified HEAD projection (selected)** retains one disposable generation and recomputes
  affected sources against the selected index.

## 4. Decision Outcome

Use a HEAD baseline for explicit comparisons. A fresh index keeps the resolver authoritative.

- Each comparison resolves identity through a fresh Markdown index. → `CAP-DOCS-document-model#graph-projection` (MUST).
- A changed target also affects incoming citations in untouched files. → `CAP-DOCS-document-model#incoming-citations` (MUST).
- Only explicit refresh can publish a baseline. → `CAP-DOCS-document-lookup#read-isolation` (MUST).
- Verification compares the incremental result with clean builds. → `CAP-DOCS-document-lookup#projection-check` (MUST).

## 5. Consequences

Every invocation still reads both sets of inputs. Changing HEAD can make a saved generation useless.
Deleting it loses no authored facts. Cypher reads continue to build their own disposable projection.

## 6. Confirmation

Compare staged and working results for the deletion fixture. Check the same inputs with reuse disabled.
Instrument projection per source on a narrow target change and verify unrelated edges survive unchanged.
