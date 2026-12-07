---
id: FB-padr-whole-supersession-needs-partial-statement
title: A PADR that wholly supersedes an ADR must still write a partial-supersession statement
scope: repo
kind: friction
category: instruction-conflict
target: RULE-decision-supersession
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-padr-whole-supersession-needs-partial-statement] A PADR that wholly supersedes an ADR must still write a partial-supersession statement

## 1. Friction / Question (friction, question)

- **Context**: Planning a proposal whose PADR replaces every decision of one accepted ADR and parts of two others.
- **Expectation**: `decision-writing` (Supersession) says a decision that replaces an earlier ADR names it in
  `supersedes` and, when it replaces all in-force decisions, the earlier ADR becomes `status: superseded`; the
  `RULE-decision-supersession` guide says a whole target is exempt from missing-statement checks.
- **Actual**: In Planning the earlier ADR is still `status: accepted` (only Development may change it), so
  `devkit rules check` on the PADR reports "supersedes target ADR-review-rule-status needs a partial statement".
- **Workaround (or Interpretation Chosen)**: wrote `Supersedes in part ADR-review-rule-status: Decision Outcome
  clauses 1 to 4, every decision it holds ...; it becomes status: superseded when this lands`, a partial statement
  that describes a whole supersession.
- **Suggestion**: let a PADR mark a target as whole (for example a `Supersedes entirely` statement form the rule
  accepts while the target is still accepted), or state in `decision-writing` that a PADR writes a partial statement
  naming all clauses until handoff and Development set the target superseded.

## Diagnostic Details

- **Reproduction**: a PADR with `supersedes` naming an accepted ADR and only a sentence saying it supersedes that ADR entirely, then
  `uv run devkit rules check <proposal dir>/`.
- **Expected / Actual**: expected no finding for a whole replacement / observed an error at the `supersedes` line.
- **Versions**: worktree at `ed47bf0a0` (plan branch of `SPEC-opt-in-contract-evidence`).
- **Conditions**: Planning worktree; target ADR `status: accepted`.
- **Workarounds Attempted**: the partial statement above; the check then passed.
- **Related Assets**: `RULE-decision-supersession` guide items 3, 6 and 8; `decision-writing` Supersession.

## Evidence

```text
[VIOLATION: RULE-decision-supersession severity=error file=docs/proposals/PROP-opt-in-contract-evidence/decisions/PADR-opt-in-contract-links.md line=6 status=open message="supersedes target ADR-review-rule-status needs a partial statement"]
```

- **Disposition**: feedback-hygiene session (dev-feedback-hygiene-fixes): normal, documented behavior; `decision-writing` (Supersession) already prescribes the whole-replacement statement naming every decision until Development sets the target superseded, and the `RULE-decision-supersession` guide now says the whole-target exemption applies to a target already `status: superseded`. New evidence would be a whole replacement that statement form cannot express.
