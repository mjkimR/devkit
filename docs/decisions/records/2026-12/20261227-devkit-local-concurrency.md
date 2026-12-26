---
id: ADR-devkit-local-concurrency
title: Design concurrency safeguards for one person
summary: "For one person directing several sessions, we favor inexpensive local checks at creation and update time to protect existing work, accepting that separate sessions can duplicate effort."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-local-concurrency] Design concurrency safeguards for one person

## 1. Context & Problem Statement

One person can start several agents on a personal project. A branch can outlive the
session that created it. Another clone can contain work that nobody has published.
Branch discovery alone cannot tell the person who is working on a proposal.

## 2. Decision Drivers

- Catch common mistakes cheaply where devkit can see the affected work.
- Keep local work simple when one person directs several sessions.

## 3. Considered Options

- Coordinate claims across clones. Published claims give cooperating clients a common
  reference but require coordination and leave unpublished activity invisible.
- Block edits while a local worktree exists. Lookup is cheap, but an interrupted
  session can leave the worktree in place indefinitely.
- Check the resource being created or changed (selected). This protects existing work
  while leaving the person to coordinate independent efforts.

## 4. Decision Outcome

The project owner chose the following design priorities for future concurrency decisions.

- Optimize for one person directing local work. Leave the assignment of work between
  people to them or their project management tools.
- Catch a duplicate workspace at creation and show where the existing one is.
  Before applying a change, check whether the affected work changed since it was read.
- Avoid inferring exclusive use of a proposal from a local or remote branch.
  Prefer the risk of duplicate effort to tracking active sessions across clones.

The current draft claim in `ADR-request-ownership-cases` §4 item 4 and the publication
rules in `INV-request-ownership` §§2.3–2.4 still govern existing commands and workflows.
Changing those contracts requires a coordinated revision.

## 5. Consequences

Two sessions may independently plan the same change. The owner set no bound on duplicate
effort. A design that checks a local target can protect that target without promising
to discover another session or prevent every concurrent edit.

## 6. Confirmation

Review only. For each proposed check, identify the resource at risk, the operation
that could damage it and the local evidence available at that point. Include an idle
worktree and two sessions editing the same source in the review.
