---
id: FB-scout-return-evidence-fields
title: "Scout return guidance leaves out fields checked by spec-delegate"
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/envelope.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-12
---

# [FB-scout-return-evidence-fields] Scout return guidance leaves out fields checked by spec-delegate

## 1. Friction / Question

- **Context**: Two read-only scouts investigated compatibility and transport during proposal Planning.
- **Expectation**: The return envelope template supplies the fields that the caller validates before recording evidence.
- **Actual**: The template describes `failure_condition` as required for challenger and reviewer.
  The delegation skill requires it for each finding. Both initial scout responses omitted this field and `diff_scope`.
- **Workaround**: Ask each scout to supply both fields and confirm the reviewed HEAD before recording the return.
- **Suggestion**: Align the template with the validation rule and list both fields in the scout return instructions.
  That saves a follow-up call per scout without weakening the evidence check.

## Diagnostic Details

- **Reproduction**: Give each independent scout the role path, assigned read scope, base and head, and ask for a scout envelope.
- **Expected / Actual**: Two complete returns expected. Both needed one follow-up.
- **Versions**: Repository revision `87049f334`.
- **Conditions**: Codex emulated read-only support roles at medium Planning effort.
- **Workarounds Attempted**: Follow-ups provided the fields at the same HEAD and unchanged snapshot.
- **Related Assets**: The spec bundle's `roles/scout.md`, `skills/spec-delegate/SKILL.md` and `skills/spec/references/envelope.md`.

## Evidence

```text
spec-delegate Procedure 3: each finding has evidence and failure_condition
envelope.md section 1: failure_condition ... (required for challenger and reviewer)
roles/scout.md Return: refers readers to that template
First returns: 5 and 3 findings, all without failure_condition
```

## Disposition

Resolved in the spec bundle under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.
The caller supplies the snapshot in `skills/spec-delegate/references/payload.md`.
`roles/scout.md` requires the returned range, a HEAD check and evidence with a failure condition for
each finding. The shared template in `skills/spec/references/envelope.md` retains the failing input
or state for reviewers and applies the field to every finding.

`test_scout_return_matches_delegation_checks` failed on the previous guidance and passed after the
changes. Review verified the distinction between scout conclusions and defect reproduction.
