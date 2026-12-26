---
id: FB-ownership-guides-missing-from-file-lookup
title: File lookup misses request ownership for two backlog guides
scope: repo
kind: friction
category: missing-capability
target: devkit docs list --file
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-ownership-guides-missing-from-file-lookup] File lookup misses request ownership for two backlog guides

## 1. Friction / Question (friction, question)

- **Context** The review traced the decisions governing shared backlog instructions and proposal rejection.
- **Expectation** An agent starting from either source path can find a capability that follows `INV-request-ownership`
  and read its rules before changing the guide.
- **Actual** The shared backlog path returned no owners. The proposal rejection path returned only
  `CAP-HARN-agent-guidance`. Neither result led to the ownership invariant.
- **Workaround** The review used the known ID `INV-request-ownership` directly.
- **Suggestion** Add the source paths to the relevant owning capabilities' entrypoints or provide a verified
  mapping to those owners. Check that following each lookup result reaches the invariant.

## Diagnostic Details

- **Reproduction** Run `uv run devkit docs list --file <path> --all-namespaces` for each source path below.
- **Expected / Actual** Both paths need a route to the ownership rules. The lookup returned zero relevant owners.
- **Versions** Repository revision `50942253d`.
- **Conditions** Both paths name the bundle sources. The lookup started without an owner ID.
- **Workarounds Attempted** Direct lookup requires knowing which invariant applies before running the search.
- **Related Assets** `.devkit/managed/development/context/settled-decisions.md` lines 18–24 describe the path,
  owner and invariant lookup sequence.

## Evidence

```text
packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/shared-backlog.md
  0 matches
packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposal-rejection.md
  1 match, CAP-HARN-agent-guidance
```

- **Disposition**: `SPEC-decision-lookup-accuracy` — Make both backlog guide paths lead to the request ownership rules.
