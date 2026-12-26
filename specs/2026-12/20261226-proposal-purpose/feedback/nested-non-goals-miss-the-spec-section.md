---
id: FB-nested-non-goals-miss-the-spec-section
title: Non-goals written as an H3 land in the carried notes at handoff
scope: repo
kind: suggestion
category: missing-capability
target: devkit spec proposal new
origin: agent
severity: noise
recurring: false
status: promoted
created_at: 2026-12-26
---

# [FB-nested-non-goals-miss-the-spec-section] Non-goals written as an H3 land in the carried notes at handoff

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The proposal scaffold and template have no Non-Goals section. Authors often write
  `### Non-goals` inside `## 3. Proposed Design & Impact`. Handoff classifies only H2 sections, so these non-goals go to
  the carried notes and the spec gets the placeholder in `3. Non-Goals`.
- **Proposed Procedure**: Add a `## Non-Goals` section to the scaffold and the annotated template.
- **Expected Benefit**: The spec starts with the agreed exclusions in the section its author and reviewers read.
- **Cost & Risk**: One more scaffolded section. The spec author can still move the notes by hand today, so no wrong
  result is known.
- **Attempted**: Measured, not changed. Moving the non-goals of `SPEC-proposal-purpose` to an H2 carries them as
  intended.

## Diagnostic Details

- **Reproduction**: Run `carry_proposal_body` on each delivered proposal as last present before its deletion.
- **Expected / Actual**: Non-goals in `non_goals`; for nested ones, `non_goals` is empty and `notes` holds them.
- **Versions**: revision `abf513bef`.
- **Conditions**: The non-goals heading is an H3 under a section that is carried as notes.
- **Workarounds Attempted**: Not applicable.
- **Related Assets**: `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py`,
  `packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py`,
  `CAP-DLV-proposal-handoff`.

## Evidence

```text
205 delivered proposals with a spec: 61 have a non-goals H3 in the carried notes and an empty non_goals part.
```

- **Disposition**: `PROP-author-guidance-clarity` — Show the optional level-two heading that carries exclusions into the spec.
