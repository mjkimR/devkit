---
id: FB-fix-verify-stage-routes-no-skill
title: The sdd-spec-bugfix fix-verify stage lists no skill while reproduce lists spec-specify
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-bugfix.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-fix-verify-stage-routes-no-skill] The sdd-spec-bugfix fix-verify stage lists no skill while reproduce lists spec-specify

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Stage `reproduce` declares `skills: [spec-specify]`; stage `fix-verify` declares `skills: []`, so spec-next routes no skill to fix-verify and the Green evidence recipe in bugfix.md is reached only because spec-specify's description names fix-verify.
- **Proposed Procedure**: Declare the skill that owns Green evidence on `fix-verify` (spec-specify today, or the evidence owner chosen for FB-bugfix-reference-carries-evidence-procedure).
- **Expected Benefit**: spec-next routes fix-verify to its recipe explicitly instead of relying on description matching.
- **Cost & Risk**: Low; a workflow test may pin the stage's skills list.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read workflows/sdd-spec-bugfix.md stages reproduce and fix-verify.
- **Expected / Actual**: Expected both evidence stages to route to the evidence recipe; actual only reproduce does.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Partly mitigated: spec-specify's description triggers on fix-verify.
- **Related Assets**: workflows/sdd-spec-bugfix.md; skills/spec-next; skills/spec-specify/SKILL.md.

## Evidence

```text
sdd-spec-bugfix.md:52  - id: reproduce ... :58  skills: [spec-specify]
sdd-spec-bugfix.md:63  - id: fix-verify ... :69  skills: []
```
- **Disposition**: session (`workflows/sdd-spec-bugfix.md`, `CAP-DLV-delivery-workflows` stage table): stage `fix-verify` declares `skills: [spec-specify]`, so `spec-next` routes it to the Green evidence recipe, and the capability's Skills cell for bugfix `fix-verify` names `spec-specify`; verified by the spec bundle tests and `just test-affected`.
