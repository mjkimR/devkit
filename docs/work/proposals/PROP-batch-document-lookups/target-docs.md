---
id: PROP-batch-document-lookups-target
title: Batch lookup contracts and verification
status: draft
proposal: PROP-batch-document-lookups
created_at: 2026-12-29
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/reference/development/reference/docs.md
---

# [Blueprint] Batch lookup contracts and verification

## 1. Capability changes

Add the following rules to `CAP-DOCS-document-lookup` alongside §§3.10–3.11. Preserve the existing
single-query contracts. Leave the request syntax and the names of output fields open for Planning.

1. **Independent lookups** — WHEN a caller submits several valid requests to one supported command,
   the CLI MUST identify each result by its input position, including repeated and empty selections.
2. **Choice evidence** — WHEN a batch contains several choice selections, each selection MUST return
   the same passages, consumers, purposes and reasons as its separate query on the same sources.
3. **Directed traversal** — WHEN a caller requests several seeds or both directions, the CLI MUST
   preserve each seed and direction as a separate traversal with its own ordered paths and usable handles.
4. **Independent continuation** — IF one result reaches a paging or traversal limit, THEN the CLI MUST
   identify how to continue that result without replaying the others.
5. **Request diagnostics** — IF one well-formed request has a lookup error or warning, THEN the CLI MUST
   associate its diagnostic with that request while retaining usable results for the others.
6. **Fresh evidence** — WHEN a caller submits a later batch after editing a source, the reader MUST apply
   the same freshness rules as a new standalone invocation.

In §4 document the supported input combinations, the order of seed and direction pairs, per-request
continuations, limits and the process exit status for mixed outcomes. Distinguish invalid input rejected
before lookup from an individual lookup failure. Keep the existing early argument checks, graph data
budgets and namespace restrictions. Apply `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and
`CAP-ADV-agent-advisory-protocol` to text sentinels, the single JSON object and warning escalation.

## 2. Use cases

Extend `UC-find-the-right-documents` with two scenarios.

- A planner compares one owner in two modes with an area query. One selection has incomplete evidence.
  The planner can attribute the warning and distinguish the valid passages for each mode.
- A Scout follows incoming and outgoing references for several rules. One seed is missing and one
  traversal needs another page. The Scout can continue that traversal and inspect a handle from another
  result without starting the whole investigation again.

## 3. Architecture and decisions

Keep lookup behavior in the documents feature. Retain the caller's responsibility to choose the questions
and verify decisive sources under `ADR-direct-scout-discovery` §4. No change to the delegation contract,
package boundaries or decision authority is proposed.

## 4. CLI reference and checks

Update `docs/reference/development/reference/docs.md` with the selected syntax, examples for both groups and
a retry of one failed request. Compare grouped and independent results in document integration tests.
Cover text, JSON, strict warnings, errors and continuation in CLI end-to-end tests.

## 5. Before and after

Today a shell loop starts one process for each selector or directed seed. The proposed commands accept
several independent requests per process. A follow-up that needs a returned handle still runs separately.

## 6. Responsibility impact

| Responsibility | Existing owner and scope | Verification |
| --- | --- | --- |
| Domain | `CAP-DOCS-document-lookup` retains the meaning of a selection and a directed path. Input position only correlates results. | Compare repeated requests, aliases and empty answers. |
| Design | `DESIGN-choice-identity` retains passage identity. The CLI groups requests without merging their evidence. | Compare scopes, reasons and distinct applications with standalone results. |
| Operations | The document CLI keeps the existing advisory and retry mechanisms. There is no persistent process to operate. | Confirm each warning, failure and continuation identifies the affected request. |
