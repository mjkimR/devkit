---
id: FB-padr-summary-placeholder-asks-y-statement
title: Planning guidance asks for a Y-statement as the PADR summary, which the 300-character limit refuses
scope: repo
kind: friction
category: other
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
origin: agent
severity: workaround
recurring: true
status: resolved
created_at: 2026-12-10
---

# [FB-padr-summary-placeholder-asks-y-statement] Planning guidance asks for a Y-statement as the PADR summary, which the 300-character limit refuses

## 1. Friction / Question (friction, question)

Category note: a guidance placeholder contradicts a command's input limit.

- **Context**: Planning of `SPEC-lighter-spec-pipeline` scaffolded three PADRs following step 2 of the `spec`
  skill's `references/planning.md`.
- **Expectation**: the documented form `--summary "<Y-statement>"` is accepted.
- **Actual**: all three commands refused with `[TARGET] --summary` ("one or two English sentences of at most 300
  characters saying what the document defines"); a Y-statement ("In the context of ..., facing ..., we decided ...,
  to achieve ..., accepting ...") runs well over 300 characters.
- **Workaround (or Interpretation Chosen)**: rewrote each summary as one sentence stating what the decision defines.
- **Suggestion**: change the placeholder in `planning.md` step 2 to `--summary "<what the decision defines, at most
  300 characters>"`. Follows `FB-padr-summary-length-unchecked` (resolved: the command now validates the length).

## Diagnostic Details

- **Reproduction**: `devkit spec proposal padr <slug> "<title>" --slug <s> --summary "<a Y-statement>"`.
- **Expected / Actual**: expected success; actual refusal.
- **Versions**: worktree `plan-lighter-spec-pipeline`.
- **Conditions**: default rules.
- **Workarounds Attempted**: shorter summary; succeeded.
- **Related Assets**: `devkit spec proposal padr`, `RULE-document-summary`, `planning.md` step 2.

## Evidence

- `planning.md` line 18: "`--summary \"<Y-statement>\"`".

## Disposition

- **Disposition (resolved)**: session change to
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md` step 2: the
  `--summary` placeholder now asks for a compact Y-statement of at most 300 characters, matching
  `decision-writing`; the decision template already uses that compact form. Verified
  by review and `devkit rules check`.
