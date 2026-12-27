---
id: ADR-reconcile-settled-intent
title: Resolve documentation drift from settled intent
summary: "For disagreements between code and documentation, we apply the decision in force to avoid asking people twice, accepting the effort of checking its scope and exceptions."
status: accepted
created_at: 2026-12-27
supersedes: [ADR-dual-source-of-truth-and-periodic-reconciliation]
---

# [ADR-reconcile-settled-intent] Resolve documentation drift from settled intent

## 1. Context & Problem Statement

Code shows what runs. The Living Spec explains the intended behavior, contracts and invariants.
A difference can expose either a stale statement or an implementation defect. Asking the owner to choose
every time repeats decisions already available to the agent.

## 2. Decision Drivers

- Use project knowledge in both SDD and Adaptive development (`ADR-devkit-document-priority` §4).
- Preserve the person's intent while reducing interruptions (`ADR-devkit-human-interaction` §4).
- Keep agents free to choose methods within their authority (`ADR-devkit-agent-autonomy` §4).

## 3. Considered Options

- Ask about every disagreement. This catches ambiguity at the cost of repeated questions.
- Follow the implementation whenever tests pass. This can turn a tested defect into a promise.
- Apply the governing decision (selected). Checking its scope and exceptions takes effort and avoids reopening settled choices.

## 4. Decision Outcome

The project owner chose to apply settled intent across devkit so people need only resolve uncertainty
or decide whether to change that intent.

Supersedes in part `ADR-dual-source-of-truth-and-periodic-reconciliation`: the requirement in §4 for the user to decide which side of each code and documentation disagreement is wrong, including during periodic review.

- Agents check the original decision in force for the actor, entry and effect.
  → `CAP-DOCS-documentation-ownership#evidence-for-applicability` (MUST)
- Within authorized work, agents correct stale documentation or fix code that violates the decision without asking again.
  → `CAP-DOCS-documentation-ownership#reconciling-drift` (MUST)
- Agents ask about intent only when it remains unclear which side is wrong or the intended outcome would have to change.
  → `CAP-DOCS-documentation-ownership#reasons-to-ask` (MUST)
- A sweep uses the decision to recommend a correction. The user still decides the finding's disposition.
  → `CAP-DLV-maintenance-sweep#drift-recommendations` (MUST), `CAP-DLV-maintenance-sweep#one-decision-round` (MUST)

The division of evidence, per-feature sync of core contract changes and periodic review of accumulated drift remain.
This decision grants no additional scope, write permission or approval.

## 5. Consequences

People can rely on earlier decisions. Agents spend effort verifying their applicability, with no bound stated.
A missing source leaves the commitment in place under `CAP-DOCS-documentation-ownership#missing-source`.

## 6. Confirmation

Review both repair directions and the unresolved case against the applicable decision.
`bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py` checks the sweep instructions.
