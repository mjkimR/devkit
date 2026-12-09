---
id: FB-rule-slug-remediation-incomplete
title: The document-reference remediation states an incomplete rule slug algorithm
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-rule-slug-remediation-incomplete] The document-reference remediation states an incomplete rule slug algorithm

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: the `RULE-document-reference` remediation says "its bold name lower-cased, other characters
  as '-'". `capability-writing` and the capability template now state the full `rule_slug` steps (backticks removed,
  apostrophes and U+2019 dropped, NFKD folding with other non-ASCII dropped, runs outside `a-z0-9` as one `-`, `-`
  trimmed at both ends).
- **Proposed Procedure**: shorten the remediation to name `capability-writing` "Rule IDs" or state the same steps.
- **Expected Benefit**: an agent fixing a citation of a rule whose name has an apostrophe or accent gets it right.
- **Cost & Risk**: advisory text change; check tests pinning the remediation.
- **Attempted**: not attempted; outside the granted write scope.

## Diagnostic Details

- **Reproduction**: run `devkit rules check` on a citation with an invalid slug and read the remediation.
- **Expected / Actual**: the full algorithm or a pointer / a partial description.
- **Versions**: branch `dev-docs-compress-sweep`.
- **Conditions**: rule names containing apostrophes, accents or leading/trailing punctuation.
- **Workarounds Attempted**: not applicable.
- **Related Assets**: `packages/devkit-docs/src/devkit_docs/features/documents/models/ids.py` `rule_slug`.

## Evidence

```text
document_reference.py:112 remediation="Cite the rule as <CAP ID>#<slug>: its bold name lower-cased, other characters as '-'"
```

## Disposition

Resolved by `SPEC-docs-sweep-follow-ups`. The `RULE-document-reference` remediation derives the slug by the Rule
IDs steps of the `capability-writing` instruction instead of restating a partial algorithm. Verified by a rule probe on
an invalid slug that prints the new remediation with the message unchanged.
