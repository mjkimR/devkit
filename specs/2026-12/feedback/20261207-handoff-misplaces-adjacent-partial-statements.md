---
id: FB-handoff-misplaces-adjacent-partial-statements
title: Proposal handoff copies the second of two adjacent partial-supersession statements into the wrong ADR
scope: repo
kind: friction
category: tool-error
target: devkit spec proposal handoff
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-handoff-misplaces-adjacent-partial-statements] Proposal handoff copies the second of two adjacent partial-supersession statements into the wrong ADR

## 1. Friction / Question (friction, question)

- **Context**: Handing off the proposal of `SPEC-external-evidence-source-scoping`, whose PADR (ADR-warning-source-keys, now in `ADR-external-evidence`) superseded
  two ADRs in part and wrote the two `Supersedes in part ...` statements on consecutive lines, with no blank line
  between them.
- **Expectation**: The handoff promotes the PADR and writes each superseded ADR's `Superseded in part by ...` pointer
  repeating the matching statement, so the handoff commit passes `RULE-decision-supersession`.
- **Actual**: The handoff wrote both pointers correctly, but also added the second statement verbatim
  (`Supersedes in part ADR-evidence-source-failure: ...`) to the body of ADR-external-evidence-sources, the target
  of the first statement. Its own pre-commit gate refused with `SPEC_HANDOFF_COMMIT_REFUSED` / `GATE_RULES_FAILED`
  ("stray partial statement ADR-evidence-source-failure is absent from supersedes"). After that line was removed,
  the rule still reported that the pointer did not repeat the statement text, because the rule reads the two
  adjacent lines in the promoted ADR as one paragraph.
- **Workaround (or Interpretation Chosen)**: Removed the stray line from ADR-external-evidence-sources, put a blank
  line between the two statements in the promoted ADR, and committed the staged handoff by hand as the refusal's
  `[FIX]` describes.
- **Suggestion**: Have the handoff (and the PADR scaffold or `RULE-decision-supersession` on PADRs) treat each
  `Supersedes in part` line as its own statement, or require a blank line between statements while still in Planning,
  so this fails in Planning rather than at handoff.

## Detail

- Planning `devkit rules check` on the PADR passed with the adjacent lines; the failure appeared only at handoff.
- The sibling statement for ADR-external-evidence-sources alone was handled correctly.

## Evidence

- Handoff output: `HANDOFF_STOPPED status=needs_recovery`, `SPEC_HANDOFF_COMMIT_REFUSED`, violation at
  `docs/decisions/2026-12/20261204-external-evidence-sources.md:16`.
- Second check after removing the stray line: "partial pointer for ADR-external-evidence-sources and
  ADR-warning-source-keys must repeat the statement text", resolved by splitting the two statement lines.

- **Disposition**: session dev-feedback-hygiene-fixes (`packages/devkit-docs/src/devkit_docs/features/documents/models/supersession.py`, `RULE-decision-supersession` guide): a statement or pointer line now ends the previous statement, so the rule check and handoff read adjacent statements separately; verified by `test_a_statement_line_ends_the_previous_statement_without_a_blank_line` and the handoff test `test_adjacent_statements_each_reach_only_their_own_adr`, both red before and green after.
