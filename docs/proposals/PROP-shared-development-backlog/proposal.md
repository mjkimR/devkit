---
id: PROP-shared-development-backlog
title: Keep a shared backlog for Adaptive and SDD
summary: Keep deferred requests across Adaptive sessions and let teams pick them up under either approach without committing to SDD at capture time.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-22
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-unified-development
boundaries:
  owns:
    - delivery/
    - documents/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-shared-development-backlog] Keep a shared backlog for Adaptive and SDD

## 1. Background & Hypothesis

During an Adaptive iteration a team notices that large imports need a cancellation option.
The team wants to revisit it after the first release. Months later a different session should
find why it mattered, see its priority and decide whether to start it. The original iteration
may have ended and the team may still be using Adaptive exclusively.

The current context records work in flight. Planned documents express agreed direction
(`CAP-DLV-adaptive-development`, “Current context record” and “Planned direction documents”).
Neither purpose fits an undecided request. The repository backlog queues draft proposals
(`CAP-DLV-backlog-and-milestones` §3.1), but proposal creation binds an SDD workflow
(`CAP-DLV-proposal-authoring` §1). Installing both approaches alone leaves this gap.

A shared repository backlog should let a team defer work without choosing a delivery method.
The first success criterion is a complete Adaptive journey, including closure.

## 2. Technical Spike Questions

- Can a lightweight draft reuse proposal IDs, milestone membership and lookup while deferring
  SDD binding? Compare that with a separate item kind feeding the same list. Check compatibility
  with existing drafts, reference resolution, namespaces and rules that infer SDD from a path.
- How can two sessions avoid starting the same request? Demonstrate recovery after a failed
  pickup without losing the request or leaving two active owners.
- What evidence lets a milestone reviewer distinguish completed Adaptive work from a dropped
  item or a transfer to SDD after the current context has been replaced?
- At what event can the source draft disappear? Compare retaining a compact disposition with
  following existing successor records. Check old links, open feedback and milestone review
  after the source has gone. Decide when to surface stale items for review.
- Can a fresh session reconstruct a decision tree from linked choices and evidence alone?
  Test a changed parent assumption with two dependent choices and an unaffected sibling.
- Compare keeping the project context file with deriving a resume view from task records.
  Account for concurrent tasks, unqueued experiments, extension headings and interrupted work.

## 3. Proposed Design & Impact

### Capture once

Prefer a lightweight draft in the existing repository backlog if it can remain independent
of SDD. Accept a short request and its rationale. Supply a stable ID and an open state.
Allow optional priority, milestone, source links and a condition for reconsideration.
A request to save work for later should require no plan, approval, effort estimate or task
assignment. Do not automatically file every observation during an iteration.

| Information | Authoritative home |
| --- | --- |
| Work to resume now | Active task evidence and the approach's current work records |
| Possible future work | Shared backlog item |
| Theme and desired outcome | Milestone linked by the item |
| Agreed product direction | Planned Living Spec document or rule |
| Formal SDD planning and decisions | SDD proposal and its decision records |

Link related material by ID. Avoid copying a queue into session context or a milestone body.

### Find and act

Offer one list and lookup path from both approaches. Show open items without milestones too.
Support filtering by milestone and state, ordering by priority, editing, deferring and dropping
with a reason. Include existing SDD drafts with their binding visible. Reading the list or
asking what to do next must leave the queue unchanged.

For an unbound item, resolve a new task at pickup using the current default or explicit entry.
The approach active at capture has no effect. An existing bound task keeps its approach.

- **Adaptive** — link the active task to the item. Keep it discoverable while paused. On
  verified completion, retain a concise outcome and evidence reference outside transient
  context. If work stops unfinished, allow an explicit return to the queue.
- **SDD** — carry the rationale, references and milestone into formal intake. Reuse the item
  or record its successor so only one request remains actionable. Keep existing approval gates.
- **Dropped** — retain the disposition separately from delivery. A transfer, drop or empty
  queue cannot by itself satisfy a milestone exit condition.

### When a proposal can leave the backlog

Separate removal from the open list from deletion of the source. Prefer event-based cleanup.
Review stale candidates during backlog or milestone review. Age alone never authorizes deletion.

| Event | Proposed handling |
| --- | --- |
| Deferred, paused or returned | Keep the item and its links. Release a claim only on an explicit return. |
| Adaptive pickup | Keep an in-progress reference through pauses and retries. Starting work is insufficient evidence of delivery. |
| Adaptive completion | Verify the result, record the outcome and evidence, then remove it from the open list. |
| SDD pickup | Keep a single route to the bound proposal. Retire the proposal directory at successful SDD handoff under `CAP-DLV-proposal-handoff` §4. |
| Drop, rejection, split or replacement | Record the authorized disposition and any successors. Preserve the reason for a drop and keep it distinct from completion. |

Before deleting a source, account for incoming links, decisions, supporting materials and
feedback. Preserve open feedback at a valid destination. Keep existing SDD retirement checks
and approval boundaries. If a destination is missing or a transfer fails, keep the source
recoverable and make retry safe. A milestone closing does not authorize a bulk purge.

### Adaptive decision tree

Start with the choices worth revisiting, including those made during immediate work. For
each consequential question, retain the chosen option, rationale, evidence, viable alternatives
and conditions for reconsideration. Distinguish a user decision from a working assumption.
Link a dependent choice to the assumption or earlier decision it relies on. Use a shared
reference when several choices rely on the same fact.

For example, a team defers import cancellation because imports finish within a second.
That assumption also informs the choice to omit progress reporting. If new measurements
show minute-long imports, surface both choices for review. Keep an unrelated file-format
choice intact. Reconsideration alone changes neither an accepted decision nor the backlog.

Keep enduring rationale in the project's decision documents and supporting evidence in linked
materials, following `CAP-DLV-adaptive-development` §4, “Product notes and resume”.
Link these from the item before retirement. Preserve the reason for a revised decision and
the route to its replacement. Avoid a decision document for every trial or a second copy of
the tree inside each proposal.

### Resume after the queue changes

Prefer retaining `.devkit/adaptive-dev.md` as the Host's mutable project checkpoint.
Preserve its source commit, existing headings, extension content, verification gaps and
in-flight recovery details (`CAP-DLV-adaptive-development`, “Current context record”).
For each queued task in flight, point to its item and relevant decisions. Immediate work
can continue without an item. Keep other active tasks visible when one finishes.

At a checkpoint, move lasting rationale to its durable home before trimming transient notes.
Replace retired item links with their outcomes or successors where still useful. If a link
cannot be resolved, report the gap and retain the recovery facts. A stale checkpoint cannot
reopen a closed item, erase a decision or change task ownership.

### Non-goals

No external tracker, mandatory backlog record for immediate work, automatic mode switching,
retroactive unbinding of SDD proposals or permanent Adaptive iteration log.

## 4. Lifecycle & Retirement Criteria

Demonstrate capture during an Adaptive task, replacement of current context, a fresh checkout,
reprioritization and completion under Adaptive without SDD artifacts. Repeat with a second
request picked up explicitly under SDD. Change the project default between capture and pickup
and again after work starts. Verify that only new work follows the changed default.

Test an unassigned item, an existing SDD draft, conflicting pickups, failed transfer, return to
queue and explicit drop. Verify milestone review against mixed outcomes and preserved links.
Removing and restoring development assets must leave the repository backlog intact.

Repeat retirement with open feedback and an interrupted transfer. Verify that retry preserves
one owner and every unresolved follow-up. Review an old deferred item without deleting it.
From a fresh checkout after checkpoint rotation, trace a retired request to its outcome and
reconsider only the choices affected by changed evidence. Resume a second paused task with
its original source and extension information intact.
