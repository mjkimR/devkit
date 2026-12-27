---
id: ADR-intent-decision-source
title: Keep a recurring human decision at its point of use
summary: "For recurring human choices, we let Intent hold the original and reserve separate ADRs for lasting technical rationale, to keep decisions usable after work ends, accepting review of attribution and scope."
status: accepted
created_at: 2026-12-27
proposal: SPEC-intent-decision-source
supersedes: [ADR-intent-records, ADR-decision-context]
---

# [ADR-intent-decision-source] Keep a recurring human decision at its point of use

## 1. Context & Problem Statement

Writing an ADR to repeat a human answer gives agents two places to maintain.
A reference to a completed work item can disappear from routine lookup.
The project owner's priority lives in `global/intent/recurring-decisions`.
The technical issue is how to carry the answer through two delivery approaches and preserve earlier sources.

## 2. Decision Drivers

- Keep the original decision discoverable when the task or branch goes away.
- Preserve human authority, current contract strength and the meaning of accepted ADRs.
- Avoid another storage and lookup protocol.

## 3. Considered Options

- Always pair the records. This preserves an indexed source but duplicates simple answers.
- Use the existing Basis and handoff draft (selected). This keeps one answer at the cost of checking attribution in prose.
- Replace earlier decisions with a new register. This would require migrating references, aliases and partial replacements.

## 4. Decision Outcome

We use the existing declarations because lookup already returns plain Basis text alongside the selected passages.

Supersedes in part `ADR-intent-records`: the §4 source requirement insofar as it requires a separate original for a new explicit recurring answer or treats illustrative examples as human decisions.

Supersedes in part `ADR-decision-context`: the §4 recording and session clauses only where they pair every lasting answer with an ADR or PADR.

- The original can be the direct Intent. A cited source still governs the clauses drawn from it. → `CAP-DOCS-documentation-ownership#sourced-statements`
- Planning carries a draft through handoff or preserves the answer on the base when dropping work. → `CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer`
- A session can record the answer alone within its existing limits. → `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts`
- A separate technical record preserves rationale a future reader cannot recover from the current contract and Intent. → `CAP-DOCS-documentation-ownership#technical-rationale`
- A final trace can omit the keyword because the target owns its strength. → `CAP-DOCS-document-model#outcome-traces`

## 5. Consequences

Readers can stop at a clear original. A reviewer still has to check who decided and what changed.
A trailing citation can become another trace target, so contextual citations precede the arrow.
Changes to accepted ADR decisions still follow `ADR-decision-ledger`. Revisit each topic when it changes.

## 6. Confirmation

Check both forms with `devkit docs choices`. Review the author's attribution, the unaffected clauses of partial
replacements and the destination of each lasting answer. Bundle tests exercise both trace forms and delivery instructions.
