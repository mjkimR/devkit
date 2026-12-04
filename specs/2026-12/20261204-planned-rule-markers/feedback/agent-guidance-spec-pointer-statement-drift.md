---
id: FB-agent-guidance-spec-pointer-statement-drift
title: The agent-guidance capability describes spec-pointer wording that the spec-pointer fragment does not carry
scope: repo
kind: friction
category: instruction-conflict
target: CAP-HARN-agent-guidance
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-agent-guidance-spec-pointer-statement-drift] The agent-guidance capability describes spec-pointer wording that the spec-pointer fragment does not carry

## 1. Friction / Question (friction, question)

- **Context**: `SPEC-planned-rule-markers` rewrote the `CAP-HARN-agent-guidance` sentence about the spec-pointer
  line (from "`docs/` is the current-state Living Spec" to "the Living Spec: current behavior and accepted direction
  on planned rules"), as its blueprint inventory asked.
- **Expectation**: The capability paragraph describes what the spec bundle's `guidance/spec-pointer.md` fragment
  projects into the root `AGENTS.md` block.
- **Actual**: The fragment holds one line (read `devkit config show`, run `get-context spec`, start with
  `/spec <intent>`, adaptive-dev guidance); it mentions neither `/spec-next` nor `docs/`, `specs/` or the Living Spec.
  The capability paragraph was already stale before this change.
- **Workaround (or Interpretation Chosen)**: Applied the blueprint wording only; left the fragment and the rest of
  the paragraph unchanged, since rewriting the paragraph is outside the spec's scope.
- **Suggestion**: Rewrite the spec-pointer paragraph of `CAP-HARN-agent-guidance` to state the fragment's current
  content, or restore the dropped clauses in the fragment if they are still wanted.

## Evidence

```text
packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/guidance/spec-pointer.md: one line, no "Living Spec"
docs/capabilities/harness/CAP-HARN-agent-guidance.md §4.3: "The spec-pointer line ... orient with /spec-next;
docs/ is the Living Spec: ... and specs/ holds feature specs."
```

## Resolution

- **Disposition**: Session fix (7dcfd069e; CAP-HARN-agent-guidance §4.3): the paragraph states what the spec-pointer fragment projects; rules check passes.
