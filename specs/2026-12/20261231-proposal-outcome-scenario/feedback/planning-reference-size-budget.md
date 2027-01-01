---
id: FB-planning-reference-size-budget
title: Separate conditional Planning instructions before another small change exhausts the size budget
scope: repo
kind: friction
category: other
target: packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-31
---

# [FB-planning-reference-size-budget] Little room for focused changes in the Planning reference

The size budget makes small additions depend on editing nearby instructions.

## 1. Friction

- **Context**. Adding the starting condition check to Planning step 3.
- **Expectation**. The change would touch just the relevant purpose instructions.
- **Actual**. The file had 21 bytes free. The first edit exceeded the budget by 490 bytes.
- **Workaround**. Shortened adjacent wording and reran contract checks.
- **Suggestion**. Move the conditional design comparison instructions to a focused reference
  with an explicit trigger. Keep the comparison itself and its tests. Verify direct and delegated
  entry paths still load it. The extra load for those cases buys room to edit the common path.

## Diagnostic Details

- **Reproduction**. Measure the file at `5edcba04f` and run the hygiene phase after adding the check.
- **Expected / Actual**. The default 12,288 byte limit left insufficient space for a six-line check.
- **Versions**. `5edcba04f` and `a5906e10f`.
- **Conditions**. Planning shares one reference across direct and delegated work.
- **Workarounds Attempted**. The shorter version passed hygiene with 49 bytes remaining.
- **Related Assets**. `RULE-skill-document-size` and the Planning contract tests.

## Evidence

```text
Original 12,267 bytes. First draft 12,778 bytes. Committed 12,239 bytes.
uv run devkit rules check --phase hygiene reported zero warnings on the committed text.
```
