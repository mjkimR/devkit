---
id: FB-delivery-evidence-skip-codes-miss-source-failure
title: The delivered-rules evidence check in CAP-DLV-delivery-workflows omits EVIDENCE_SOURCE_FAILED from its skip codes
scope: repo
kind: change-request
category: instruction-conflict
target: CAP-DLV-delivery-workflows
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-delivery-evidence-skip-codes-miss-source-failure] The delivered-rules evidence check in CAP-DLV-delivery-workflows omits EVIDENCE_SOURCE_FAILED from its skip codes

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `CAP-DLV-delivery-workflows` section 3 rule 15 says the delivered-rules evidence check is
  skipped on `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_COLLECTION_FAILED`, while the
  `spec-sync` skill and the `reconcile-reviewer` role also skip on `EVIDENCE_SOURCE_FAILED`, which
  `CAP-DOCS-contract-evidence` section 3.7 rule 5 defines for a declared evidence source that cannot run.
- **Proposed Procedure**: add `EVIDENCE_SOURCE_FAILED` to the skip codes of rule 15, so the contract and the guidance
  name the same four codes.
- **Expected Benefit**: a reviewer checking the guidance against the contract no longer finds a mismatch.
- **Cost & Risk**: one contract sentence; the guidance and its test already use four codes.
- **Attempted**: not changed here: the gap predates `SPEC-review-verified-rules`, whose rule 18 text was carried into
  rule 15 unchanged; the reconcile reviewer reported it as an older gap outside `diff_scope`.

## Evidence

```text
CAP-DLV-delivery-workflows rule 15: "On EVIDENCE_PLUGIN_DISABLED, EVIDENCE_COLLECTION_UNAVAILABLE or
EVIDENCE_COLLECTION_FAILED the check is skipped"
spec-sync SKILL.md and reconcile-reviewer.md: the same three codes plus EVIDENCE_SOURCE_FAILED
```

## Resolution

- **Disposition**: Session fix (docs/capabilities/delivery/CAP-DLV-delivery-workflows.md section 3 rule 15): the skip codes now name `EVIDENCE_SOURCE_FAILED` with the other three, matching the `spec-sync` skill, the `reconcile-reviewer` role and CAP-DOCS-contract-evidence; a repository search found no other current document or bundle source with the omission (ADR records left as history); rules check passes.
