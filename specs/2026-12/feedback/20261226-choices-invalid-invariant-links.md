---
id: FB-choices-invalid-invariant-links
title: Strict choice lookup follows invalid invariant links and drops valid siblings
scope: repo
kind: friction
category: tool-error
target: devkit docs choices
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-choices-invalid-invariant-links] Strict choice lookup follows invalid invariant links and drops valid siblings

## 1. Friction / Question (friction, question)

- **Context** A post-merge check compared the choices an owner inherits through `invariants` in four small fixtures.
- **Expectation** Only a capability can follow invariant documents through this field.
  If an entry cannot be resolved, the reader reports `DOCS_CHOICES_INCOMPLETE` alongside usable choices.
- **Actual** Strict lookup accepted a capability as the target and a use case as the follower.
  A number beside a valid invariant ID hid the valid choice and produced an empty `Applies` diagnostic.
- **Workaround** Isolating the valid link recovered its choice. The review found no affected live record.
- **Suggestion** Check the follower kind and each target separately before following links.
  Report invalid entries with their source, reason and remedy. Keep the choices from valid entries.

## Diagnostic Details

- **Reproduction** Run `uv run devkit docs choices --owner <ID> --strict --text` for each owner and list below.
- **Expected / Actual** The first two invalid links contributed choices without a warning.
  The mixed list lost the usable row that the control returned.
- **Versions** Repository revision `50942253d`.
- **Conditions** Each declaration used `Subject: acting` and `Scope: all`.
  Only the invariant document had `Owning area: none`. Both targets declared a choice named `#host` with a basis.
- **Workarounds Attempted** The control used the valid ID alone and returned one choice.
- **Related Assets** `CAP-DOCS-document-model#followed-invariants`, `CAP-DOCS-document-lookup#partial-selection`
  and `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py` lines 46–69.

## Evidence

```text
Owner       invariants      Strict result                         Exit
CAP-X-demo  [CAP-X-other]   CAP-X-other#host                        0
UC-demo     [INV-right]     INV-right#host                          0
CAP-X-demo  [INV-right, 42] empty Applies, no INV-right#host        1
CAP-X-demo  [INV-right]     INV-right#host                          0
```

- **Disposition**: `SPEC-decision-lookup-accuracy` — Check follower and target kinds and keep valid choices in mixed lists.
