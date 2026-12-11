---
id: FB-envelope-scope-extension-prose-duplicates-cli
title: worker-records.md restates the scope-extension field constraints the envelope CLI already enforces
scope: repo
kind: suggestion
category: redundant-step
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-envelope-scope-extension-prose-duplicates-cli] worker-records.md restates the scope-extension field constraints the envelope CLI already enforces

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: worker-records.md spells out every `--scope-extensions-file` field constraint (exact file, positive task ordinal, single-line reason without parentheses, nonempty AC list owned by the task) for each worker to read.
- **Proposed Procedure**: Let `devkit workflow envelope worker --scope-extensions-file` be the authority: its refusal already names the failing field and constraint (envelope/model.py), and its generic `fix` text could list all four constraints. Shrink the prose to the field names and a pointer to the refusal; leave the AC-ownership check to `worker inspect` (SPEC_WORKER_SCOPE_EXTENSION_INVALID) and say so.
- **Expected Benefit**: Fewer bytes in a reference every Development worker reads; one place to change the constraints.
- **Cost & Risk**: Low. A worker learns the constraints on refusal rather than up front, costing one retry; the ownership constraint is not checked at envelope time, so the prose must still say where it is checked. The premise that the CLI lacks validation is not accurate: per-field validation exists.
- **Attempted**: Hypothesis; source read only.

## Diagnostic Details

- **Reproduction**: Read authoring.py around the --scope-extensions-file parse and model.py parse_scope_extensions.
- **Expected / Actual**: Expected the prose to add nothing beyond the CLI; actual prose duplicates the CLI's per-field checks.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: packages/devkit/src/devkit_agt/features/workflow/services/envelope/{authoring.py,model.py}; packages/devkit-spec/src/devkit_spec/features/worker/usecases/inspect.py.

## Evidence

```text
model.py: "{where}.path: expected an exact literal repository-relative file path"
model.py: "{where}.task: expected a positive scanner task ordinal"
model.py: "{where}.reason: expected one nonempty line without parentheses"
model.py: "{where}.requirements: expected a nonempty list of unique AC IDs"
authoring.py fix: "Pass a YAML list of exact paths, positive task ordinals, reasons and AC requirements"
worker-records.md: "{path, task, reason, requirements}: exact repository-relative file, positive checklist scanner task ordinal, nonempty single-line reason without parentheses, nonempty AC ID list owned by that task."
```
- **Disposition**: dismissed (user): the saving is modest and the change needs a pinned test edit.
