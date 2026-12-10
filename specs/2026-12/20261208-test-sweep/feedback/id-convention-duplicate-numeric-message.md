---
id: FB-id-convention-duplicate-numeric-message
title: RULE-id-convention may report the number-based identifier message twice for one file
scope: repo
kind: question
category: tool-error
target: packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-08
---

# [FB-id-convention-duplicate-numeric-message] RULE-id-convention may report the number-based identifier message twice for one file

## 1. Friction / Question (friction, question)

- **Context**: Strengthening `test_formal_kinds.py` (F7.1 of the test-sweep unit) to assert exact per-file messages.
- **Expectation**: One violation per distinct problem in a file.
- **Actual**: For a formal role document named with a numeric identifier (`<PREFIX>-123`), the leaf observed the
  `Date- or number-based identifier reference "<PREFIX>-123"` message twice in the messages for that one file. The
  test compares a set, so the duplicate is neither pinned nor rejected.
- **Workaround (or Interpretation Chosen)**: Left the set comparison and the product unchanged; the duplicate is out
  of the unit's scope.
- **Suggestion**: Confirm whether the rule emits the message once for the ID and once for a reference to it; if it is
  a duplicate, deduplicate in the rule and change the test to an exact list.

## Diagnostic Details

- **Reproduction**: unknown; observed once by a leaf while running
  `packages/devkit-docs/tests/integration/features/documents/test_formal_kinds.py`.
- **Expected / Actual**: one message expected; two identical messages observed.
- **Versions**: worktree of SPEC-test-sweep on base 144d24b6a.
- **Conditions**: numeric-identifier case of the formal kinds test.
- **Workarounds Attempted**: none.
- **Related Assets**: RULE-id-convention, `test_formal_kinds.py` numeric case.

## Evidence

```text
assert set(messages_for(IdConventionRule(), tmp_path, numeric, doc(f"{prefix}-123"))) == {misplaced(...), 'Date- or number-based identifier reference "<PREFIX>-123"'}
leaf return: "numeric identifier violation reported twice for one file (duplicate message; not pinned)"
```

- **Disposition**: dismissed: normal behavior; RULE-id-convention reports once per occurrence line, and the fixture writes the ID on two lines (frontmatter and heading).
