---
id: FB-decision-trace-for-drafted-rule-unspecified
title: decision-writing gives no trace form for a clause restated by a rule drafted in an existing document
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-decision-trace-for-drafted-rule-unspecified] decision-writing gives no trace form for a clause restated by a rule drafted in an existing document

## 1. Friction / Question (friction, question)

- **Context**: Writing PADR Decision Outcome traces for rules this proposal drafts in `target-docs.md` under
  capability documents that already exist, and counting how existing ADRs wrote the same case.
- **Expectation**: `decision-writing` names one trace form per case: the backticked `<CAP ID>#<rule-slug>` for a
  restating rule and plain ID plus `(planned)` for a restating document that does not exist yet.
- **Actual**: The common case, an existing document whose restating rule is only drafted, has no form. Authors
  improvised `(planned, MUST)` after an unbackticked ID with a backticked `#slug`, `(planned) rule "<title>"` and
  `rules "<a>" and "<b>"`, while `spec-sync` rewrites only the "`<CAP ID>` the **Name** draft" form on landing.
  Of 437 trace clauses in accepted ADRs, 143 use the instruction's form; 56 planned clauses all name a document that
  already existed, and 10 name rule titles that no longer match any rule.
- **Workaround (or Interpretation Chosen)**: The PADRs of this proposal use the "`<CAP ID>` the **Name** draft" form
  that `spec-sync` rewrites.
- **Suggestion**: Add the drafted-rule case to `decision-writing` Decision Outcome Clauses with the form `spec-sync`
  rewrites, and say that `(planned)` applies only to a document that does not exist yet.

## Evidence

```text
decision-writing.md:48-50 covers only "the backticked ID ... #<rule-slug>" and "a restating document that does not exist yet".
ADR-docs-root-archive-placement Decision Outcome: "→ CAP-DOCS-document-model `#archive-placement` (planned, MUST)"
ADR-warning-contract-validation Decision Outcome: "CAP-DOCS-contract-evidence (planned) rule \"Validation with warnings\" (MUST)"; no rule has that name.
FB-promoted-adr-keeps-draft-citations-after-landing (resolved): spec-sync rewrites "the **Name** draft" citations on landing.
```

- **Disposition**: dev-docs-guidance-hygiene (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md`, 13 ADRs under `docs/decisions/2026-12/`): Decision Outcome Clauses now give the "`<CAP ID>` the **Name** draft" trace for a rule drafted in an existing document and limit `(planned)` to a document that does not exist yet; 44 landed `(planned)` traces were rewritten to backticked rule IDs, and two section traces of `ADR-docs-root-archive-placement` that name no rule were left; verified by `devkit sync`, `devkit rules check` and `devkit rules check -p hygiene` (2 `DOCS_ADR_TRACE_PLANNED_STALE` notices left, both section traces).
