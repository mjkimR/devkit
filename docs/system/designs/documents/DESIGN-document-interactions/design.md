---
id: DESIGN-document-interactions
title: "Reopening UX interaction evidence"
status: active
summary: "How UX matrices identify rows and validate a route handle across graph reads without saving interaction data."
area: documents
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/services/content.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/matrix.py
---

# [DESIGN-document-interactions] Reopening UX interaction evidence

A route can combine two actions whose feedback differs. An edit to either row must invalidate the old
detail request even if the count stays the same. The graph reconstructs each route from the current
input texts and checks the complete evidence before returning a page.

## Row identity

`GraphPathsUseCase` and content queries use the same row projection. Encode the canonical source ID,
a NUL, its workspace-relative path, a NUL and the decimal start and end offsets joined by a colon
as UTF-8. The 16-byte BLAKE2b digest in lowercase hexadecimal is the `occurrence` join key.
Feedback and resolved step text contribute to the route evidence separately.

## Handle datasheet

`graph paths --matrix` emits the token in each route's `handle` field. `graph detail HANDLE` reads it
on another invocation without the view options of the listing. Neither command stores a handle or an interaction.

Use compact UTF-8 JSON with no ASCII escaping, no extra spaces and the following field order.
Encode absent values as null. The seed is the array of canonical ID and physical path.

1. Group rows by route and retain each occurrence once. Sort by start, end and occurrence ID.
2. Hash the concatenated JSON objects with SHA-256, without separators. Each object contains
   `source, path, line, start, end, occurrence, cells, trigger, item, steps, global_reason, target, capabilities`.
   The cells and repeated bindings retain authored order. Each binding uses
   `written, id, path, key, reason, line, text, fragment, rule_error`.
3. Encode the context array of matrix name, direction, seed and coordinate. The namespace and history flag stay out,
   because a view shows all rows of a route or none.
   Element/action uses three empty strings for the coordinate array. Step/element uses use case ID,
   key and path, or a gap name followed by two empty strings.
4. Append the raw evidence digest to the encoded context. Compute SHA-256 and keep the first 16 lowercase hex
   characters.
5. Prefix that result with `m-<matrix initial><direction initial>-<tag>-`. The tag is the first
   16 lowercase hex characters of SHA-256 over the JSON array of seed, source path and display trigger.
   `GraphDetailUseCase` uses the tag to narrow the search and checks the complete token for equality.

For example, the incoming element/action route from `UX-browse-formal-documents` to
`UX-read-supporting-artifact` at source span [2943, 3104) has row ID
`1397e8c9d40343ade639cf8da47db88b` and handle
`m-ei-36d57a089c2585c5-9644fde0ff93c355`.
The corresponding step/element token starts with `m-si-` and has a different final digest.

## Authority boundary

`CAP-DOCS-document-model#interaction-provenance` owns the source evidence.
`CAP-DOCS-document-lookup#matrix-traceability` and `CAP-DOCS-document-lookup#matrix-evidence-change`
own expansion and stale-handle refusal. See `ADR-ux-interaction-occurrences` for the shared projection choice.

## Update triggers

Recheck on a change to row fields, the inputs in the example, route grouping, coordinate order or handle
encoding. Run `uv run devkit docs graph paths UX-read-supporting-artifact --direction in --matrix element-action`
and open its first handle with `uv run devkit docs graph detail HANDLE`.
