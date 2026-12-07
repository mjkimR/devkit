---
id: FB-historical-rule-citations-unchecked
title: A rule citation in a historical document is never checked, so deleting a rule leaves a silent dangling citation
scope: repo
kind: suggestion
category: missing-capability
target: RULE-document-reference
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-historical-rule-citations-unchecked] A rule citation in a historical document is never checked, so deleting a rule leaves a silent dangling citation

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `RULE-document-reference` reports an unresolved document ID even in historical documents. A superseded ADR is historical, and in it a `<CAP ID>#<slug>` whose slug no longer exists is not reported. Two operations can leave such a citation silently:
  - a delivered `Replaces` rule deletes the replaced rule;
  - a same-prefix document absorbs a deleted document's ID as an alias, without the cited slug.
- **Proposed Procedure**: Report it at info or warning severity for historical documents, without asking for a rewrite of history. The remediation names the commit where the rule last existed, or accepts the citation as history. As an alternative, a hygiene notice could list dangling historical rule citations on demand.
- **Expected Benefit**: An agent following an old decision learns that the cited clause is gone, and does not conclude that the citation is wrong or open a different rule with a similar name.
- **Cost & Risk**: The scan reuses the existing fragment check. Superseded ADRs that cite many replaced rules could produce noisy reports, which a non-error severity contains.
- **Attempted**: Hypothesis. Observed in code during the Planning of `SPEC-unified-docs-root-archive`, which keeps whole archived documents resolvable but leaves this rule-level gap out of scope.

## Diagnostic Details

- **Reproduction**: Not reproduced with a fixture. Read from the source.
- **Expected / Actual**: Expected: a historical citation of a missing rule is reported, at least at low severity. Actual: the fragment is checked only when the file is not historical.
- **Versions**: Planning branch HEAD 28154dbe8.
- **Conditions**: Two superseded ADRs exist at HEAD, and neither cites a rule slug today, so no live instance was found.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `ADR-capability-rule-ids`, `CAP-DOCS-document-model#terminal-statuses`.

## Evidence

```text
document_reference.py:12,29 — in historical files a stale rule citation is not reported (ADR-capability-rule-ids rule 8)
document_reference.py:340 — the fragment is checked only when the file is not historical
document_reference.py:325-355 — unresolved IDs in historical documents are still reported
```
- **Disposition**: dismissed by the user: no historical document cites a missing rule today, leaving historical rule citations unchecked is a deliberate decision of `ADR-capability-rule-ids`, and a check without a concrete failure adds noise; revisit with a new ADR if a dangling historical citation causes a real misreading.
