---
id: FB-invariant-documents-drops-lasting-answer
title: The rule draft of invariant-documents would drop the lasting-answer permission of a session
scope: repo
kind: change-request
category: docs-mismatch
target: docs/work/proposals/PROP-invariant-documents/target-docs.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-26
---

# [FB-invariant-documents-drops-lasting-answer] The rule draft of invariant-documents would drop the lasting-answer permission of a session

## 2. Suggestion / Change Request

- **Current Procedure**: The accepted `SPEC-invariant-documents` replaces
  `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` with a full text based on the wording before
  `SPEC-decision-context`. That text has no permission to record a lasting answer.
- **Proposed Procedure**: Before its Development writes the draft, merge the sentence that starts "WHEN the user gives an
  answer for later cases" and the changed last sentence of the current rule, with the citation of `ADR-decision-context`.
- **Expected Benefit**: The rule keeps agreeing with the ADR, `context/sdd.md` and the session workflow.
- **Cost & Risk**: Two sentences of a draft. If it is missed, a session must open a spec Unit for one answer again.
- **Attempted**: Not edited here, because proposals lie outside the write scope of this Unit.

## Diagnostic Details

- **Reproduction**: Compare the draft **Session without unit and artifacts** with the current rule.
- **Expected / Actual**: The replacement keeps what it does not mean to change; it drops one permission.
- **Versions**: Seen on the branch of `SPEC-decision-context`.
- **Conditions**: Any order in which that proposal is developed after `SPEC-decision-context`.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `CAP-DLV-delivery-workflows`, `ADR-decision-context`.

## Evidence

```text
Draft: "Removing a `[planned]` marker, a lasting design record, a contract change and any other Living Spec change
raise the depth to `spec`". No sentence of the draft names an answer for later cases.
```

## Disposition

- **Verified disposition**: `SPEC-invariant-documents` wrote the replacement with the sentence that starts "WHEN the user gives an
  answer for later cases" and the changed last sentence, both unchanged, into
  `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts`. `context/sdd.md` and the session workflow agree. A word
  comparison with the base and an independent review found no lost permission, and
  `packages/devkit-development/tests/integration/bundles` checks both session texts.
