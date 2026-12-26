---
id: FB-direction-records-references-unchecked
title: Broken references in direction records pass the rules check
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference
origin: agent
severity: noise
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-direction-records-references-unchecked] Broken references in direction records pass the rules check

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `RULE-document-reference` checks indexed documents, background files and quick references. A
  record under `direction/intents/` with an unknown ADR and an unknown rule ID passes. `devkit docs choices` reports only
  the source named in the declaration.
- **Proposed Procedure**: Resolve the IDs that files under `direction/` cite, as for background files.
- **Expected Benefit**: A renamed rule or ADR surfaces in the change that renames it instead of leaving a stale record.
- **Cost & Risk**: Small. No such record exists yet, so nothing breaks; wait until the first records exist.
- **Attempted**: The gap was reproduced. The change is a hypothesis.

## Diagnostic Details

- **Reproduction**: In a copy of the workspace, add an Intent record whose `Basis` cites an unknown ADR and whose body
  cites an unknown rule ID, then run `uv run devkit rules check <file>`.
- **Expected / Actual**: Two unresolved references expected; the check reported none.
- **Versions**: Revision 86350c0dd.
- **Conditions**: The file has no `id` and lies under `docs/direction/intents/delivery/`.
- **Workarounds Attempted**: `devkit docs choices --subject <key>` reports the unknown ADR in `Basis`, not the rule ID.
- **Related Assets**: `CAP-DOCS-document-model#direction-placement`, `CAP-DOCS-document-lookup#partial-selection`.

## Evidence

```text
devkit rules check .../direction/intents/delivery/broken.md
[SUMMARY: errors=0 warnings=0 infos=0 notices=0 fixed=0 rules=26]

devkit docs choices --owner global/intent/broken
[WARN] (DOCS_CHOICES_INCOMPLETE) .../broken.md:8: missing, superseded or ambiguous evidence ADR-missing-thing
```

- **Disposition**: `PROP-decision-lookup-accuracy` — Check rule and decision citations in the project's Intent records.
