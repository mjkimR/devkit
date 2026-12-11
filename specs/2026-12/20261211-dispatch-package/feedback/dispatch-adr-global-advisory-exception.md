---
id: FB-dispatch-adr-global-advisory-exception
title: ADR-global-tool-dispatch-invocation omits the user-global advisory exception
scope: repo
kind: change-request
category: instruction-conflict
target: docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-dispatch-adr-global-advisory-exception] ADR-global-tool-dispatch-invocation omits the user-global advisory exception

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `ADR-global-tool-dispatch-invocation` supersedes
  `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part for the `orchestrate-codex` skill's `devkit codex`
  calls only. Two of its sentences claim more: "every other agent-facing devkit invocation keeps `uv run devkit`"
  (section 4) and "The replaced clause continues to hold for every agent-facing devkit invocation except the
  `orchestrate-codex` skill's `devkit codex` calls". `CAP-DIST-global-scope#global-advisory-commands` already makes
  advisories raised at global scope use the bare `devkit ... --global` form, so both sentences read against an active
  rule. `SPEC-dispatch-package` could only repair references in this ADR, not change its decision text.
- **Proposed Procedure**: When `FB-global-scope-adr-follow-up` item 2 records the user-global exception (a partial
  supersession of `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` limited to user-global installations), also
  narrow these two sentences of `ADR-global-tool-dispatch-invocation` to name that exception, or let the new record
  state that it amends them.
- **Expected Benefit**: The accepted decisions agree with `CAP-DIST-global-scope`; a later reader does not rewrite
  global advisories to `uv run devkit`.
- **Cost & Risk**: Wording edits to one ADR; it is a decision-text change the Host or user confirms.
- **Attempted**: Not attempted; the Development payload admitted the ADR for reference repair only
  (reconcile-check-01 #4 of `SPEC-dispatch-package`).

## Evidence

```text
docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md: "every other agent-facing devkit invocation keeps `uv run devkit`"
docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md: "The replaced clause continues to hold for every agent-facing devkit invocation except the orchestrate-codex skill's devkit codex calls"
docs/capabilities/distribution/CAP-DIST-global-scope.md rule 15: "the command MUST carry --global and use the bare devkit form, never uv run devkit"
```

## Disposition

- **Disposition (resolved)**: `SPEC-feedback-followups` (AC-12) narrows the two sentences of `ADR-global-tool-dispatch-invocation` so they name the user-global advisory exception (`ADR-user-global-advisory-invocation`) beside the `orchestrate-codex` exception; the decision is otherwise unchanged. Verified by `devkit rules check` and code review round 1.
