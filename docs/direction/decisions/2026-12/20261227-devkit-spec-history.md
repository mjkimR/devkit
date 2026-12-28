---
id: ADR-devkit-spec-history
title: Keep current project knowledge in docs
summary: "For developers starting a later change, we keep the current account in docs and treat completed specs as occasional history, accepting that details of past work may be lost."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-spec-history] Keep current project knowledge in docs

## 1. Context & Problem Statement

A completed spec records what a task set out to do. Later changes can make that
account obsolete. If a lasting constraint appears only in an old task, the next
developer has to find that task and work out whether the constraint still holds.

## 2. Decision Drivers

- Let people and agents find the current intent and contracts when starting a change.
- Keep the effort spent on past work proportional to how seldom it is consulted.

## 3. Considered Options

- Use completed specs as a primary reference. This preserves the sequence of changes
  but makes readers reconstruct the current state.
- Keep `docs/` current and consult completed specs for history (selected). This takes
  maintenance at delivery time and leaves some details of past work dispensable.

## 4. Decision Outcome

The project owner chose the following priorities for development after a task ends.

- Keep the knowledge needed for later development up to date in `docs/`.
- Treat completed specs as work logs. Consult them occasionally for questions about
  a particular task and keep them out of routine searches for current information.
- The owner accepts losing a completed task's log. Preserving the log for its own
  sake has little value.

This decision sets a priority for future designs. It authorizes no deletion.
Existing history lookup and open feedback follow `CAP-DOCS-document-model#historical-documents`.
Prerequisite checks still use completed spec IDs under `CAP-DLV-backlog-and-milestones` §3.3.

## 5. Consequences

Keeping `docs/` current takes effort. Losing a log can make the steps of a past task
harder to reconstruct. The owner set no bound on these costs.

## 6. Confirmation

Review only. Can an agent find the current contract of a changed command in `docs/`
without reconstructing it from completed plans and reviews?
