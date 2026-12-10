---
id: PADR-read-only-playbook-offer-non-blocking
title: Read-only playbook offers do not hold intake
summary: A read-only playbook candidate is named in the classification line and intake continues; only a writing candidate waits for the user's answer before work starts.
proposal: PROP-lighter-spec-pipeline
supersedes: [ADR-decision-ledger]
status: draft
created_at: 2026-12-10
---

# [PADR-read-only-playbook-offer-non-blocking] Read-only playbook offers do not hold intake

## 1. Context & Problem Statement

`ADR-decision-ledger` (selected in `ADR-decision-ledger`: "Discover at intake, confirm first") and
`CAP-HARN-agent-guidance#playbooks-offered-at-intake-run-on-confirmation` end every intake reply that carries a
playbook candidate with the offer and wait for the answer before a Unit, branch or edit is created. A read-only
candidate (a report or an inspection) changes nothing, yet stops the task until the user answers.

## 2. Decision Drivers

- Fewer intake stops.
- Nothing of a playbook runs before the user invokes it.
- A writing procedure never starts on an ambiguous request (the reason "apply directly" was rejected).

## 3. Considered Options

1. Name a read-only candidate in the classification line and continue; wait only for a writing candidate.
2. Keep the wait for every candidate.
3. Apply candidates directly (rejected before: an ambiguous request could run a deletion procedure).

## 4. Decision Outcome

Option 1 (user).

Supersedes in part `ADR-decision-ledger`: the wait that follows a read-only candidate's offer.
A candidate still runs only on the user's explicit invocation; a candidate whose procedure writes files, records,
branches or remote state keeps the offer-and-wait.

## 5. Consequences

- Good: an intake with a read-only candidate proceeds in the same reply.
- Bad: classifying a candidate as read-only is the agent's reading of its description; a playbook that does not
  state whether it writes is treated as writing.

## 6. Confirmation

`packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py` pins both branches.
