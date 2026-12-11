---
id: FB-reconcile-waiver-key-unnamed
title: spec-sync names no key for a reconcile target's waiver rationale
scope: repo
kind: friction
category: docs-mismatch
target: the spec-sync skill (step 2 reconcile.md example)
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-reconcile-waiver-key-unnamed] spec-sync names no key for a reconcile target's waiver rationale

## 1. Friction / Question (friction, question)

- **Context**: Writing `reconcile.md` targets with `resolution: waived` for `SPEC-essential-package`.
- **Expectation**: The step 2 example shows every field a waived target needs.
- **Actual**: The example comment says "waived (with a substantive rationale)" but shows no key; `waiver:` (the key
  envelope findings use) was refused by `RULE-reconcile-contract`, whose remediation names `rationale`.
- **Workaround (or Interpretation Chosen)**: Renamed the key to `rationale` after the rule check.
- **Suggestion**: Add a waived target with its `rationale:` key to the spec-sync step 2 example.

## Evidence

```text
RULE-reconcile-contract: targets[46] waiver of docs/development/reference/adaptive.md needs a rationale of at least
20 non-whitespace characters, has 0 ... targets: [{file, resolution: modified|waived, rationale}]
```

## Disposition

- **Disposition (resolved)**: `SPEC-feedback-followups` (AC-03) adds a waived target with its `rationale:` key to the spec-sync step 2 `reconcile.md` example in the spec bundle source, synchronized to the managed copy. Verified by `devkit sync --check` (exit 0), `devkit rules check` and code review round 1.
