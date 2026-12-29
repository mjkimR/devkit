---
id: FB-codex-moonshot-role-unavailable
title: Codex lists a brief-only design role that a Planning worker cannot start
scope: unknown
kind: friction
category: tool-error
target: collaboration.spawn_agent
origin: agent
severity: workaround
recurring: true
status: dismissed
created_at: 2026-12-28
---

# [FB-codex-moonshot-role-unavailable] Codex lists a brief-only design role that a Planning worker cannot start

## 1. Friction / Question

- **Context**. Two Codex Planning workers attempted a brief-only design assignment in separate worktrees.
- **Expectation**. The role listed by the host should accept a design brief without repository context.
- **Actual**. The advertised name was unavailable. The projected name was unknown to the host.
- **Workaround**. The retrieval worker compared its own alternatives and kept the missing independent design visible.
- **Suggestion**. The Host should compare the live role registry with the selected projection in a fresh session.
  Distinguish a host availability problem from a projection mismatch before changing the bundle.

## Diagnostic Details

- **Reproduction**. Select the advertised brief-only role with fresh context in a nested Planning assignment.
- **Expected / Actual**. A design reply was expected. Neither retrieval attempt launched a child.
- **Versions**. devkit-essential 0.3.0, revision `7fca56071009e8c9116676fefcf2d2c7079a54a7`. Host version unknown.
- **Conditions**. Codex emulated projection. The retrieval worktree passed `uv run devkit sync --check`.
- **Workarounds Attempted**. Tried the projected name after the advertised name failed. The context-routing
  worker independently reported the unavailable agent type.
- **Related Assets**. `.codex/agents/moonshot-designer.toml`, `spec-delegate` host guidance.
  `FB-moonshot-live-isolation-check-not-run` concerns an earlier Claude Code session.

## Evidence

```text
retrieval, advertised moonshot       agent type is currently not available
retrieval, projected moonshot-designer   unknown agent_type 'moonshot-designer'
context routing, worker report      agent type currently not available
```

## Disposition

The pre-sync runtime role list differed from the synchronized projection. Both attempts to use
the optional role failed. Planning completed controlled comparisons and independent challenges.
There is no evidence that a shipped change is needed. Reconsider if this recurs in a fresh
session whose registry matches the projection. This dismissal records no repair.
