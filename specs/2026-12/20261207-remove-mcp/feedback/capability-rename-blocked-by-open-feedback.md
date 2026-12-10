---
id: FB-capability-rename-blocked-by-open-feedback
title: Renaming a capability ID fails rules because open feedback records outside the unit cite the old ID
scope: repo
kind: friction
category: instruction-conflict
target: RULE-document-reference
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-capability-rename-blocked-by-open-feedback] Renaming a capability ID fails rules because open feedback records outside the unit cite the old ID

## 1. Friction / Question (friction, question)

- **Context**: A unit renamed a capability (old ID kept in `aliases`) following the living-spec-writing rename rule.
- **Expectation**: The rename rule says to keep the old ID as an alias so existing references still resolve; completed
  specs are history and stay as written.
- **Actual**: `RULE-document-reference` reported every open feedback record under `specs/` that cites the old ID as an
  error ("is an alias of ...; reference ..."). Those records are outside a unit's normal write scope, so the unit
  could not pass `devkit rules check` with the rename.
- **Workaround (or Interpretation Chosen)**: Reverted the rename and kept the old ID; the rename is reported as a
  follow-up for the Host.
- **Suggestion**: Either treat alias citations in feedback records like history (accept them), or state in the rename
  rule that the open feedback citing the old ID is part of the rename's write scope.

## Diagnostic Details

- **Reproduction**: `git mv` a capability to a new ID with the old ID in `aliases`, then `uv run devkit rules check`.
- **Expected / Actual**: Expected alias resolution; got 5 errors in open feedback records under `specs/`.
- **Versions**: repository head at the time of `SPEC-remove-mcp`.
- **Conditions**: open feedback records in other spec bundles and `specs/<month>/feedback/`.
- **Workarounds Attempted**: revert of the rename (passed).
- **Related Assets**: `.devkit/managed/docs/instructions/living-spec-writing.md` rename rule, `RULE-document-reference`.

## Evidence

```text
[VIOLATION: RULE-document-reference severity=error file=specs/2026-11/feedback/<record>.md ... message="CAP-INT-mcp-services is an alias of CAP-INT-scoped-cli-integration; reference `CAP-INT-scoped-cli-integration`"]
```

- **Disposition**: dismissed: already addressed; the proposal template has a rename own the `specs/**/feedback/` records citing the old ID, and `devkit rules fix` rewrites them (living-spec-writing). Fresh evidence: a rename unit whose scope held those records and still failed.
