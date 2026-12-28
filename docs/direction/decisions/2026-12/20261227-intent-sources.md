---
id: ADR-intent-sources
title: "Keep recurring human answers and their sources in Intent"
summary: "For recurring trade-offs, we let Intent carry a direct answer or cite its governing decision to avoid repeated questions and duplicate records, accepting review of attribution and scope."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-intent-records
  - ADR-intent-decision-source
supersedes: [ADR-decision-context]
---

# [ADR-intent-sources] Keep recurring human answers and their sources in Intent

## 1. Context & Problem Statement

A person's priority and the cost they accept stand in the consequences of an ADR, while the lookup at the point
of choice
returns capability rules. An agent that meets a case the rules do not name has to reconstruct the priority or ask again.
An answer given in a conversation is lost with it. `ADR-human-decision-authority` settles who may change a commitment and
leaves open how a settled one is applied and kept.

Writing an ADR to repeat a human answer gives agents two places to maintain.
A reference to a completed work item can disappear from routine lookup.
The project owner's priority lives in `global/intent/recurring-decisions`.
The technical issue is how to carry the answer through two delivery approaches and preserve earlier sources.

## 2. Decision Drivers

- A person settles a recurring trade-off once.
- An agent's inference never passes as a human decision.
- Each statement keeps one owner.
- Little to maintain, and easy to withdraw.

- Keep the original decision discoverable when the task or branch goes away.
- Preserve human authority, current contract strength and the meaning of accepted ADRs.
- Avoid another storage and lookup protocol.

## 3. Considered Options

### Record a settled trade-off once and act on it (ADR-intent-records)

- **Links and ADRs alone**: nothing new to maintain, but the priority stays away from the choice, and nothing tells an
  agent to proceed or to keep an answer.
- **A section in each capability**: close to the rule, but a trade-off shared by several features gets several owners.
- **An ID-free Intent record in the reserved directory** (original selection, revised below): one owner that the
  lookup already reads, but one more
  document that has to follow its ADR.
- **An indexed document kind with an ID**: references are checked, but it adds an ID scheme and a kind to every reader.
- **A person writes or confirms each record**: the clearest authority, but it asks people again for what they decided.

### Keep a recurring human decision at its point of use (ADR-intent-decision-source)

- Always pair the records. This preserves an indexed source but duplicates simple answers.
- Use the existing Basis and handoff draft (selected). This keeps one answer at the cost of checking attribution
  in prose.
- Replace earlier decisions with a new register. This would require migrating references, aliases and partial
  replacements.

## 4. Decision Outcome

### Applying the answer

- We keep a settled recurring trade-off in an Intent record, because the lookup finds it where the choice comes
  up and a person need not repeat it. (ADR-intent-records)
- The record states situation, priority, open choices, when to ask and examples. (ADR-intent-records) →
  `CAP-DOCS-document-model#intent-record-form`
- Agents act on it without asking for the same decision again. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#settled-trade-off`
- They ask about it only for a change to the commitment, an unresolved conflict or an uncovered choice beyond
  their discretion. (ADR-intent-records) → `CAP-DOCS-documentation-ownership#reasons-to-ask`
- The human decision wins over a record that differs from it. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#source-before-record`
- A missing source changes neither the current rules nor the commitment. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#missing-source`
- A named human decision supports each commitment. An inference or gate approval alone cannot supply it.
  (ADR-intent-records) → `CAP-DOCS-documentation-ownership#sourced-statements`
- A fully sourced record needs no confirmation. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#no-repeated-confirmation`
- An answer for later cases is recorded before the task ends. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#kept-answer`
- A question names the cases that each option covers. (ADR-intent-records) →
  `CAP-DOCS-documentation-ownership#scope-in-the-question`
- The docs bundle ships the instruction and template. (ADR-intent-records) →
  `CAP-DOCS-docs-bundle#intent-writing`

### Recording and carrying the answer

- We use the existing declarations because lookup already returns plain Basis text alongside the selected
  passages. (ADR-intent-decision-source)
- Intent can carry the original answer directly. Each cited source still governs the part drawn from it.
  Examples can illustrate an answer without becoming human decisions. (ADR-intent-decision-source) →
  `CAP-DOCS-documentation-ownership#sourced-statements`
- Planning carries a draft through handoff or preserves the answer on the base when dropping work.
  (ADR-intent-decision-source) → `CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer`
- A session can record the answer alone within its existing limits. (ADR-intent-decision-source) →
  `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts`
- A separate technical record preserves rationale a future reader cannot recover from the current contract and
  Intent. (ADR-intent-decision-source) → `CAP-DOCS-documentation-ownership#technical-rationale`
- A final trace can omit the keyword because the target owns its strength. (ADR-intent-decision-source) →
  `CAP-DOCS-document-model#outcome-traces`

Supersedes in part `ADR-decision-context`: the §4 recording and session clauses only where they pair every lasting answer with an ADR or PADR.

## 5. Consequences

- **Positive**: People confirm only new priorities, costs and freedoms. Agents get one place to look before they ask.
- **Negative / Risks**: An agent can misread an ADR and record it without a question. The named source
  and the priority quoted in the report are the safeguards. A record can fall behind its ADR, because only the ID in its
  declaration is checked.
- **Follow-up**: If a record is found to state an unsourced priority, reconsider confirmation for new records.

Readers can stop at a clear original. A reviewer still has to check who decided and what changed.
A trailing citation can become another trace target, so contextual citations precede the arrow.
Changes to accepted ADR decisions still follow `ADR-decision-ledger`. Revisit each topic when it changes.

## 6. Confirmation

A bundle test checks that the instruction and template ship and that `devkit docs choices` reads a record made from the
template. Review only: whether a record says what its source says, and whether an agent asks needlessly.

Check both forms with `devkit docs choices`. Review the author's attribution, the unaffected clauses of partial
replacements and the destination of each lasting answer. Bundle tests exercise both trace forms and delivery instructions.
