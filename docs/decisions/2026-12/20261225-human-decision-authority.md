---
id: ADR-human-decision-authority
title: Who may change a commitment
summary: "For changes to shared commitments, we judge authority from the human decision and its limits at each affected statement, to protect both outcomes and freedom across moves, accepting review of the reasoning."
proposal: SPEC-human-decision-authority
status: accepted
created_at: 2026-12-25
---

# [ADR-human-decision-authority] Who may change a commitment

## 1. Context & Problem Statement

A rule can state both a person's choice and a consequence of that choice. A reader
can know where to edit it and still miss which parts may change. Repeated decisions
to delegate a fix can harden into a requirement that removes the option to act
directly. An owner reference alone does not explain that distinction.

## 2. Decision Drivers

- Keep human choices effective across edits, including a choice to leave room for judgment.
- Let ordinary work continue without repeated approval.
- Preserve one owner per statement when subjects move.

## 3. Considered Options

- Keep only document references. They suffice when the governing passage is clear
  but leave mixed commitments ambiguous.
- Explain authority at the statement where needed (selected). Reviewers assess the
  reasoning, and the explanation travels with the rule.
- Maintain a classification register. It duplicates decisions and adds another update
  whenever a shared subject moves.

## 4. Decision Outcome

We explain authority at the owning statement when needed because the same document
can protect a choice and leave its means open.

- Human priorities carry scope, precedence and limits on risk and cost. → `CAP-DOCS-documentation-ownership` the **Steering values** draft (MUST).
- Local choices bind only within project discretion. → `CAP-DOCS-documentation-ownership` the **Package discretion** draft (MUST).
- The governing basis follows the commitment across owners. → `CAP-DOCS-documentation-ownership` the **Authority at the owner** draft (MUST).
- A change to a protected result or freedom requires a human decision covering its cumulative effect and extent. → `CAP-DOCS-documentation-ownership` the **Protected changes** draft (MUST).
- Within those limits an agent can revise reversible means. → `CAP-DOCS-documentation-ownership` the **Ordinary choices** draft (MAY).
- An inference depends on a demonstrated implication from applicable premises. → `CAP-DOCS-documentation-ownership` the **Derived consequences** draft (MUST).
- The responsible person resolves unsupported departures. → `CAP-DOCS-documentation-ownership` the **Unresolved authority** draft (MUST).
- A one-off exception ends with its approved scope. → `CAP-DOCS-documentation-ownership` the **Temporary exceptions** draft (MUST).
- An explicit lasting revision changes the governing choice and its affected contracts. → `CAP-DOCS-documentation-ownership` the **Lasting revisions** draft (MUST).

## 5. Consequences

Routine work needs no extra label. A reviewer may have to follow several clauses to
establish what a person decided. A missing basis can leave the affected change pending.

## 6. Confirmation

Review only. Check a mixed rule before and after transfer, a local choice beyond
project limits and successive recommendations that would close a protected option.
Confirm that a one-off decision cannot justify changing the next task's default.
