---
title: Keep reported rule status independent of the host
summary: "Read when an external test toolchain is missing and an agent must decide which evidence to report or require during worktree setup."
---

# Keep reported rule status independent of the host

Subject: evidence-availability
Owning area: documents
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-external-evidence` §4, Availability and failure, records the user's choice of partial reports and worktree setup.

## Situation

An agent needs rule evidence on a host that lacks a configured test toolchain. A consumer could mistake
a missing collection for evidence that no test names a rule.

## Priority

Show usable evidence without letting a missing toolchain decide a rule’s status.
Consumers must handle unknown status. No cost bound stated.

## Left open

The user kept the option to install viewer dependencies only when needed. No further discretion stated.

## Ask first

Ask the project owner before reversing this priority, exceeding the accepted cost or removing a choice left open.
This includes making every new worktree install the viewer toolchain or treating an uncollected rule as uncovered.

## Examples

- A fresh worktree can show a link established by a counted test. Leave other affected rules without a status
  unless a marker establishes one (`CAP-DOCS-contract-evidence#status-without-a-source`).
- A malformed index is a broken source. The report fails (`CAP-DOCS-contract-evidence#source-failure`).
  A strict caller can also fail on the warning for an unavailable source (`CAP-DOCS-contract-evidence#unavailable-source`).
