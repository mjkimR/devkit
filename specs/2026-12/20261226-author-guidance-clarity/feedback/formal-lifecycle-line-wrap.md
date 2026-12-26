---
id: FB-formal-lifecycle-line-wrap
title: A line break in the docs instruction stops lifecycle fixtures
scope: repo
kind: friction
category: other
target: packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-26
---

# [FB-formal-lifecycle-line-wrap] A line break in the docs instruction stops lifecycle fixtures

## 1. Friction

A literal whitespace check in a test fixture makes a prose line break affect unrelated scenarios.

- **Context**. Tightening the shared docs instruction left “source provenance” on adjacent lines.
- **Expectation**. A line wrap within the same list item preserves the instruction.
- **Actual**. The shared fixture failed during setup for twelve lifecycle tests across both approaches.
- **Workaround**. Kept the phrase together and moved the break one word earlier.
- **Suggestion**. Normalize whitespace in the assertion or use the existing guidance assertion on the
  relevant item. Keep the checks for reclassification and source provenance.

## Diagnostic Details

- **Reproduction**. Run `just test-affected --base 13dfe4cf1 --tier all` on 06a804d35.
- **Expected / Actual**. Both approaches should load the guidance. Setup raised an assertion at line 271.
- **Versions**. Python 3.12.8, pytest 9.1.1.
- **Conditions**. The installed Markdown wraps between the two words.
- **Workarounds Attempted**. Moving the line break at f0d15cd8f restored all twelve scenarios.
- **Related Assets**. `living-spec-writing.md` and `docs_support/formal_lifecycle.py`.
  `FB-formal-lifecycle-harness-pins-adaptive-wording` addressed ownership of Adaptive guidance,
  a separate issue.

## Evidence

`initialize` checks `"source provenance" in writing` against raw Markdown. The same text passed
the docs bundle's paragraph-based check before the line break moved.

## Disposition

`packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py` now uses the shared Markdown rule
assertion for each required phrase. A line wrap inside an item preserves the phrase.
The regression in `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py`
failed on the wrapped phrase before the fix and passed afterward. It also rejects either missing requirement.
All 12 SDD and Adaptive formal document lifecycle scenarios passed.
