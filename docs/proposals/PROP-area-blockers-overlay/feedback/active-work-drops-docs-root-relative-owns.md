---
id: FB-active-work-drops-docs-root-relative-owns
title: Active work ignores boundaries.owns entries written docs-root-relative
scope: repo
kind: friction
category: docs-mismatch
target: packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-09
---

# [FB-active-work-drops-docs-root-relative-owns] Active work ignores boundaries.owns entries written docs-root-relative

## 1. Friction / Question (friction, question)

- **Context**: Planning `PROP-area-blockers-overlay`, whose blockers reuse the active-work path mapping.
- **Expectation**: `CAP-DLV-proposal-planning#active-proposals` reports each file entry of `boundaries.owns` under
  `docs/` as `via=owns`, so a reviewing proposal's owned documents carry its active work.
- **Actual**: proposals write `owns` entries docs-root-relative (`capabilities/documents/`,
  `architecture/ARCH-04-1-ecosystem-boundaries.md`), as the proposal template's examples and the existing proposals
  do; the provider keeps only entries starting with `docs/`, so `owns` contributes no path for current proposals and
  only `target-docs.md` targets map.
- **Workaround (or Interpretation Chosen)**: the blockers design inherits the mapping unchanged and states the limit as
  a risk in `PADR-blockers-overlay`.
- **Suggestion**: settle one form: map docs-root-relative file entries as documents under the docs root, or have
  `RULE-proposal-boundaries` require the `docs/` prefix.

## Evidence

```text
active_work.py:271-284 keeps an owns entry only when it starts with docs/ and is not a directory.
PROP-area-blockers-overlay/proposal.md and PROP-host-only-delivery-model/proposal.md list owns as capabilities/..., architecture/...
```
