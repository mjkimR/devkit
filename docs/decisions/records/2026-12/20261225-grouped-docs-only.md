---
id: ADR-grouped-docs-only
title: Use grouped document paths in every live checkout
summary: For project and package owners, we use one grouped layout in live checkouts to keep discovery and writes consistent, accepting a manual move in existing repositories.
proposal: SPEC-purpose-grouped-docs
supersedes: [ADR-purpose-grouped-docs]
status: accepted
created_at: 2026-12-25
---

# [ADR-grouped-docs-only] Use grouped document paths in every live checkout

## 1. Context & Problem Statement

Inferring a layout from installed files lets one old file change where the next document goes.
It also makes readers inspect unrelated files. Owners can move their repositories manually.

## 2. Decision Drivers

- Keep document locations predictable at every project and package root.
- Protect existing files during partial moves.
- Preserve access to evidence recorded at earlier revisions.

## 3. Considered Options

- **Keep both layouts.** Owners can defer a move. Every consumer needs to agree on the selected root.
- **Grouped paths only (selected).** One set of paths serves live work. Owners handle the move.

## 4. Decision Outcome

- Live projects and packages use grouped paths. → `CAP-DOCS-docs-bundle#root-selection` (MUST).
- Old files block dependent writes until the owner moves them manually.
  → `CAP-DOCS-docs-bundle#conflicting-writes` (MUST).
- Historical evidence keeps its recorded paths. A historical target binds only to a unique grouped
  owner in the checkout. → `CAP-TRACE-code-entrypoints#reconcile-document-side` (MUST).

Supersedes in part `ADR-purpose-grouped-docs`: the clause retaining the installed layout of each root until explicit migration.

## 5. Consequences

An old tree needs a manual move before normal work resumes. A mixed tree exposes only its
grouped documents to live lookup. Neither sync nor document fixes relocate files.

## 6. Confirmation

Check old and mixed roots with `test_docs_skeleton.py` and `test_layouts_and_authoring.py`.
Verify historical targets against `CAP-TRACE-code-entrypoints#reconcile-document-side`.
