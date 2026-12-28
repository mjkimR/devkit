---
id: ADR-dismiss-untriggered-feedback
title: Dismiss deferred or unreproduced feedback instead of keeping it open on a trigger
summary: "For feedback that is deferred or whose cause is unreproduced, we dismiss it with the evidence that would warrant a new item instead of keeping it open on a count or time trigger, to keep the open backlog actionable, accepting that a recurrence must be recorded again with fresh evidence."
status: accepted
created_at: 2026-12-04
---

# [ADR-dismiss-untriggered-feedback] Dismiss deferred or unreproduced feedback instead of keeping it open on a trigger

## 1. Context & Problem Statement

Only `open` feedback is actionable (`ADR-feedback-lifecycle-ledger`), yet hygiene kept items open that no one could
act on yet. FB-code-condition-rule-deferred stayed open with the trigger "after five specs", and nothing rechecks
such a count, so the item sat in every open listing without an owner. FB-isolated-execution-group-identity recorded
an incident whose cause was never reproduced; keeping it open waited on a new occurrence that would bring its own
evidence anyway. The `feedback-hygiene` playbook said to keep an item open when evidence was insufficient to
recommend a destination, which covered both cases.

`ADR-feedback-lifecycle-ledger` already lets a recorder write a new item when evidence contradicts a dismissal's
reason, but it does not say that a deferred or unreproduced item is dismissed rather than kept open.

## 2. Decision Drivers

- The open backlog holds only items someone can act on now.
- No trigger that nothing rechecks: counts of specs, dates or "if it happens again".
- A later occurrence still reaches the backlog, with the evidence the first record lacked.
- No new status, field or command.

## 3. Considered Options

- **Dismiss with the reopening evidence named** (selected): the backlog stays actionable and the existing
  dismissed-hit lookup routes a recurrence to a new item; a recurrence costs one new record.
- **Keep the item open with a count or time trigger**: preserves the record in the backlog, but no mechanism
  rechecks the trigger, so the item never moves and dilutes every open listing.
- **Add a `deferred` status or trigger field**: makes waiting explicit, but changes the feedback status vocabulary
  in devkit-docs and devkit-spec and still needs something to evaluate the trigger.

## 4. Decision Outcome

We decided to dismiss such items and name the evidence that would warrant a new one.

- Hygiene dismisses an item whose next step waits only on a count or time trigger, or whose cause could not be
  reproduced, instead of keeping it open. → `CAP-DOCS-document-model` Feedback lifecycle (MUST)
- The dismissal reason names the fresh evidence that would warrant a new item, such as a new occurrence or a review
  that misses the case. → `CAP-DOCS-document-model` Feedback lifecycle (MUST)
- A new occurrence with fresh evidence opens a new item that cites the dismissed ID; the dismissed item is never
  reopened. This is the dismissed-hit case of the recording lookup in `ADR-feedback-lifecycle-ledger`.
- An item stays open while a fact that hygiene can check now decides its destination, or while a partial direct fix
  reports its remaining scope; `ADR-feedback-lifecycle-ledger`'s terminal-outcome clauses are unchanged.
- This decision refines `ADR-feedback-lifecycle-ledger` without superseding any of its clauses: the open backlog
  stays actionable and a recurrence still reaches it through the existing lookup, with no new status.

## 5. Consequences

- **Positive**: open listings show only actionable items; a dismissal states what would bring the observation back.
- **Negative / Risks**: a recurrence is recorded as a new item, and a recorder who misses the dismissed hit loses
  the link to the earlier record.
- **Follow-ups**: none.

## 6. Confirmation

Review of `feedback-hygiene` dispositions against Decision Outcome; `CAP-DOCS-document-model` Feedback lifecycle
restates the clauses.
