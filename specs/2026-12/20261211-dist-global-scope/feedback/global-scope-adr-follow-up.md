---
id: FB-global-scope-adr-follow-up
title: The global-scope decisions need an ADR repair outside the Development write scope
scope: repo
kind: change-request
category: instruction-conflict
target: docs/decisions/2026-12/20261211-dist-global-scope-root.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-global-scope-adr-follow-up] The global-scope decisions need an ADR repair outside the Development write scope

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `SPEC-dist-global-scope` Development wrote `CAP-DIST-global-scope` and scoped the
  `uv run devkit` MUST of `CAP-DIST-context-and-playbooks` with an exception for user-global advisories (decision D1:
  bare `devkit <verb> --global ...`). Two decision records were left as they are because the Development payload did
  not admit `docs/decisions/`:
  1. `ADR-dist-global-scope-root` (promoted at handoff, `proposal: SPEC-dist-global-scope`) still cites the drafts by
     name: "`CAP-DIST-global-scope` (planned)", the **Receipt path base** edit and the **Global scope reuse** draft.
     `spec-sync` step 1 asks for a reference repair to the written IDs.
  2. `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` still says "`uv run devkit` on every path"; no ADR records
     the D1 exception the capability now states.
- **Proposed Procedure**: The Host (or a follow-up unit) repairs the citations in `ADR-dist-global-scope-root` to
  `CAP-DIST-global-scope#global-flag`, `#global-state-directory`, `#global-write-boundary`,
  `#explicit-global-selection` (and the other rules it names), `CAP-DIST-sync-and-transactions` §1 and
  `ARCH-05-4-distribution-components` principle 6, and records the D1 exception in that ADR (or a new one) with a
  partial supersession of `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` limited to user-global
  installations. A handoff that promotes an ADR should also admit it as a reference-repair write path in the
  Development payload (`spec-delegate` payload reference, Workers).
- **Expected Benefit**: The accepted decisions agree with the active capabilities; a later reader does not "fix"
  global advisories back to `uv run devkit`.
- **Cost & Risk**: Wording-only edits to two ADRs; the second is a decision change the Host or user confirms.
- **Attempted**: Not attempted; both paths are outside the worker's write scope. Review findings review-01 #10 and
  reconcile-check-01 #2, #3 carry the evidence.

## Evidence

```text
docs/decisions/2026-12/20261211-dist-global-scope-root.md: "CAP-DIST-global-scope (planned)" (5 times), "the **Receipt path base** edit", "the **Global scope reuse** draft"
docs/decisions/2026-10/20261022-keep-uv-run-as-the-agent-facing-devkit-invocation.md:45: "The documented agent-facing form is `uv run devkit` on every path."
docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md: "The user-global installation, which no project environment runs, is the one exception"
```

## Disposition

- **Disposition (resolved)**: Item 1 was done by `SPEC-dispatch-package`: `ADR-dist-global-scope-root` now cites the written `CAP-DIST-global-scope` rule IDs. Item 2: `SPEC-feedback-followups` (AC-11) records decision D1 of `SPEC-dist-global-scope` as `ADR-user-global-advisory-invocation`, which supersedes `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part for user-global advisories; the older ADR carries the reciprocal notice. The payload suggestion is already covered by the spec-delegate payload reference (promoted ADRs admitted for reference repair). Verified by `devkit rules check` (`RULE-decision-supersession`) and code review round 1.
