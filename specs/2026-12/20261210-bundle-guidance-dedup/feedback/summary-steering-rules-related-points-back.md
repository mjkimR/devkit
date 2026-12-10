---
id: FB-summary-steering-rules-related-points-back
title: Summary and steering rules name living-spec-writing as related after their mechanics moved to the guides
scope: repo
kind: suggestion
category: redundant-step
target: packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-summary-steering-rules-related-points-back] Summary and steering rules name living-spec-writing as related after their mechanics moved to the guides

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `RULE-document-summary` and `RULE-steering-documents` declare
  `related=("docs:living-spec-writing",)`, and `devkit rules explain` prints it. Since `SPEC-bundle-guidance-dedup`
  the rule guides own the summary and steering mechanics, and `living-spec-writing` keeps a one-line essence with a
  pointer back to `devkit rules explain`.
- **Proposed Procedure**: Drop or retarget the `related` tuples of both rules, and reword the `CAP-GOV-spec-rules`
  sentence that lists summary and steering among the rules whose judgment lives in `living-spec-writing`.
- **Expected Benefit**: An agent following RELATED from explain output does not land on a pointer back to the same
  output.
- **Cost & Risk**: Code change in two use cases and their tests; no finding changes.
- **Attempted**: Hypothesis; left out of `SPEC-bundle-guidance-dedup` (no behavior change in its scope).

## Diagnostic Details

- **Reproduction**: `uv run devkit rules explain RULE-document-summary`, then read the `living-spec-writing`
  Summaries line.
- **Expected / Actual**: Expected RELATED to add information; actual it leads to a one-line pointer back.
- **Versions**: Branch head of `SPEC-bundle-guidance-dedup`.
- **Conditions**: Always.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `document_summary.py`, `steering_documents.py`, `CAP-GOV-spec-rules`.

## Evidence

```text
document_summary.py: related=("docs:living-spec-writing",); living-spec-writing Summaries: one line plus `devkit rules explain RULE-document-summary`.
```

## Disposition

- **Disposition (resolved)**: `SPEC-dedup-feedback-fixes` drops `related` from `RULE-document-summary` and
  `RULE-steering-documents`, so `devkit rules explain` prints no RELATED line for them, and `CAP-GOV-spec-rules` no
  longer lists them among the rules whose judgment lives in `living-spec-writing`. Verified by
  `packages/devkit-docs/tests/integration/bundles/docs/test_rule_guide_ownership.py` (AC-05).
