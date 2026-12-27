---
id: ADR-single-owner-backlog
title: Use proposal state and protect local changes
summary: "For one person directing multiple sessions, we check proposal state, local workspace collisions and changes to affected sources to protect existing work, accepting duplicate effort and a race after the last comparison."
status: accepted
created_at: 2026-12-27
supersedes: [ADR-request-ownership-cases, ADR-shared-request-ownership, ADR-delivery-classification, ADR-proposal-acceptance, ADR-roadmap-and-milestones-ledger]
---

# [ADR-single-owner-backlog] Use proposal state and protect local changes

## 1. Context & Problem Statement

A published Planning branch can survive an interrupted session. A separate clone can hold work that no
branch lookup reveals. A writer can also lose a local edit by restoring an old draft after a failed approval.

## 2. Decision Drivers

- Protect the work the operation can overwrite, including during recovery.
- Keep local decisions inexpensive under `ADR-devkit-local-concurrency`.
- Preserve evidence for actual transfers, approvals and retries.

## 3. Considered Options

- Keep published claims. They coordinate participating clones at the cost of publication and cleanup for idle work.
- Reserve drafts with local branches. An abandoned checkout would still prevent unrelated draft maintenance.
- Check the affected resource (selected). This catches local collisions and stale reads while allowing duplicate effort.

## 4. Decision Outcome

Use local evidence at creation and update time because a branch name cannot establish that a session is active.

Supersedes in part `ADR-request-ownership-cases`: the plan branch claim, dedicated claim commit and retention of the claim on postponement in §4 item 4, and the claimed draft confirmation and automatic branch discard in item 5.

Supersedes in part `ADR-shared-request-ownership`: the interpretation of single validated publication as excluding independent offline draft work in §5. The transfer itself still needs one validated publication.

Supersedes in part `ADR-delivery-classification`: the remaining absence of a local or fetched Planning branch and fetch requirement for session reclassification.

Supersedes in part `ADR-proposal-acceptance`: the absence of a local or fetched Planning branch for direct acceptance and the unconditional restoration of status on gate refusal.

Supersedes in part `ADR-roadmap-and-milestones-ledger`: the Next work condition that a plan or development branch alone makes a Unit in progress.

- A formal draft keeps its recorded state regardless of Planning refs. → `INV-request-ownership#draft-state`
- Listings expose the Planning ref separately. → `CAP-DLV-proposal-planning#discovery-is-dynamic`
- Direct acceptance retains its base checkout and approval checks. → `CAP-DLV-proposal-planning#one-writer-of-an-acceptance`
- A new worktree checks local paths and branches without probing remotes. → `CAP-WT-task-worktrees` §2
- A writer preserves changed sources even during rollback. → `INV-request-ownership#source-comparison`
- A transfer still publishes one validated change against the observed integration tip. → `INV-request-ownership#single-publication`
- A retry recognizes its own published transition by durable evidence. → `INV-request-ownership#retry-reuses`

## 5. Consequences

An idle branch can remain available for explicit continuation. No competing-branch fetch, claim commit or
joint publication of a draft and a Planning ref is needed. Independent sessions can duplicate effort.
A local comparison cannot prevent a write between the last check and the update.

## 6. Confirmation

Compare draft eligibility with no matching branch, a local branch and a stale remote-tracking ref.
Repeat a workspace start and compare its path, files and branch tip. Change a source before writing and
again before rollback and verify that both changes survive. Run `devkit docs model check INV-request-ownership`.
