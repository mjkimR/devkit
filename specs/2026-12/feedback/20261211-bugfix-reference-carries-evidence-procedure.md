---
id: FB-bugfix-reference-carries-evidence-procedure
title: spec-specify's bugfix reference also owns the reproduce and fix-verify evidence procedure
scope: repo
kind: suggestion
category: other
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-specify/references/bugfix.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-bugfix-reference-carries-evidence-procedure] spec-specify's bugfix reference also owns the reproduce and fix-verify evidence procedure

Nature: a skill reference holds a second job outside the skill's purpose.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: spec-specify writes spec.md; its references/bugfix.md also defines how the `reproduce` and `fix-verify` stages record Red and Green evidence, so spec-specify's description now triggers on those stages.
- **Proposed Procedure**: Move the evidence procedure into the workflow's Evidence contract (sdd-spec-bugfix) or a dedicated skill, leaving bugfix.md to the bugfix spec content.
- **Expected Benefit**: spec-specify keeps one job; stage routing and evidence rules live where the stages are defined.
- **Cost & Risk**: Moves text and possibly a routing edge; guidance tests and spec-next routing must follow. Related: FB-fix-verify-stage-routes-no-skill.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read spec-specify SKILL.md description and references/bugfix.md.
- **Expected / Actual**: Expected spec-specify to write specs only; actual it also carries stage evidence recording.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec-specify/SKILL.md; skills/spec-specify/references/bugfix.md; workflows/sdd-spec-bugfix.md.

## Evidence

```text
spec-specify description: "...and records a spec bugfix's evidence. Use ... at workflow stage `specify`, `characterize`, `reproduce` or `fix-verify`."
bugfix.md: evidence commands with "--base <ref> --head $(git rev-parse HEAD)" for reproduction and fix
```
- **Disposition**: dismissed (user): the evidence procedure's placement in `references/bugfix.md` is deliberate (d5949235f), and `fix-verify` now routes to `spec-specify` (FB-fix-verify-stage-routes-no-skill).
