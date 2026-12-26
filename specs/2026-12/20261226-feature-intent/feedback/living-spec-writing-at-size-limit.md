---
id: FB-living-spec-writing-at-size-limit
title: living-spec-writing has no room left under its tested size limit
scope: repo
kind: suggestion
category: context-overflow
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-living-spec-writing-at-size-limit] living-spec-writing has no room left under its tested size limit

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A test limits the instruction to 12288 bytes. It now has 12281. Every added row or line needs
  unrelated sentences to be cut first, and other tests pin many of them.
- **Proposed Procedure**: Move a part that only some readers need, such as the glossary rules or the retirement steps,
  into its own instruction with a read condition.
- **Expected Benefit**: The next fact type or authority rule fits without trimming other directives.
- **Cost & Risk**: Tests and other instructions name the current sections and would move with them.
- **Attempted**: The trimming was done here. The split is a hypothesis.

## Diagnostic Details

- **Reproduction**: Add one table row to the fact-type table and run `test_formal_doc_checkpoints_guidance.py`.
- **Expected / Actual**: Room for one row expected; the size assertion failed.
- **Versions**: Revision 0a17dbcad.
- **Conditions**: `SPEC-invariant-documents` also adds a row to this table.
- **Workarounds Attempted**: Six sentences were shortened without losing a directive.
- **Related Assets**: `CAP-DOCS-documentation-ownership#fact-type-routing`.

## Evidence

```text
assert len(guide.encode()) <= 12288
AssertionError: assert 12485 <= 12288
```

- **Disposition**: `PROP-author-guidance-clarity` — Recover space in the writing guidance while preserving its instructions and size limit.
