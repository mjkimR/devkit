---
id: FB-lettered-rule-number-gets-no-rule-id
title: A capability rule numbered with a letter suffix (12a.) gets no rule ID and cannot be cited by a contract marker
scope: repo
kind: friction
category: docs-mismatch
target: CAP-DLV-test-management
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-lettered-rule-number-gets-no-rule-id] A capability rule numbered with a letter suffix (12a.) gets no rule ID and cannot be cited by a contract marker

## 1. Friction / Question (friction, question)

- **Context**: Backfilling `contract` markers on the `devkit-catalog` tests; `test_verification_ownership.py` verifies
  the bold-named rule "Worker ownership" of `CAP-DLV-test-management`.
- **Expectation**: Every bold-named numbered rule of a capability has a resolvable rule ID.
- **Actual**: The rule is written as `12a. **Worker ownership**: ...`. `12a.` is not a Markdown ordered-list marker,
  so the rule has no ID: the slug worker-ownership is missing from the evidence report and fails
  collection with `DOCS_RULE_UNRESOLVED`.
- **Workaround (or Interpretation Chosen)**: The test was tagged only with `CAP-DLV-test-management#independent-groups`,
  whose stated behavior it also asserts; the Worker ownership rule stays outside the counted rules.
- **Suggestion**: Renumber the rule as an ordinary list item in `CAP-DLV-test-management`, or have a rule check flag a
  bold-named rule line whose number does not parse as a list item.

## Evidence

```text
docs/capabilities/delivery/CAP-DLV-test-management.md:71: 12a. **Worker ownership**: WHEN recommending delegated verification, ...
devkit docs evidence -n 0 --format json: no rule id ending in #worker-ownership
@pytest.mark.contract("CAP-DLV-test-management#worker-ownership") -> DOCS_RULE_UNRESOLVED at collection
```

## Resolution

- **Disposition**: Session fix (7dcfd069e; CAP-DLV-test-management, CAP-DLV-adaptive-development and the citing ADRs): the five lettered rules are renumbered and get rule IDs listed by `devkit docs evidence`; rules check passes.
