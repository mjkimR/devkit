---
id: FB-reader-misses-history-of-a-conflict
title: The document reader sees only present files when it judges conflicting ownership
scope: repo
kind: friction
category: other
target: packages/devkit-docs/src/devkit_docs/features/documents/models/workspace.py
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-26
---

# [FB-reader-misses-history-of-a-conflict] The document reader sees only present files when it judges conflicting ownership

## 1. Friction / Question (friction, question)

The nature is a gap between a rule and what the reader can see.

- **Context**: Comparison of each request ownership rule with the commands.
- **Expectation**: `INV-request-ownership#conflicting-evidence` also covers a neutral record that was bound before and missing,
  looping or competing links to a former owner.
- **Actual**: The reader judges the markers of the present files. The Host has to check history and return links by the
  `shared-backlog` instruction.
- **Workaround (or Interpretation Chosen)**: The rule stays, and the instruction carries both checks.
- **Suggestion**: Decide whether a hygiene check should follow the return links. A history check in each load would be costly.

## Evidence

```text
MAT-request-ownership-current-state, "Current by text": the entry on conflicting-evidence.
```

- **Disposition**: Dismissed — The Host already checks history and reciprocal return links under `INV-request-ownership#conflicting-evidence` and `shared-backlog`. Keep those checks. Reconsider automatic traversal if a concrete conflict escapes them.
