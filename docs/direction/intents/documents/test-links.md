---
title: "Link tests selectively to important rules"
summary: "Read when deciding which capability or invariant rules to link to tests and what a missing link means for delivery."
---

# Link tests selectively to important rules

Subject: test-links
Owning area: documents
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to recommend test links only for important rules and to let work proceed without a link.

## Situation

A devkit contributor writes a test or reviews the evidence for a capability or invariant rule.

## Priority

Recommend links only for important rules. A missing link alone never blocks work.
The owner accepts gaps in lookup by rule on this personal project, with no bound stated.

## Left open

Contributors judge which rules merit a link. Existing testing obligations still apply.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Making links a completion condition for any class of rules would cross this line.

## Examples

- Ordinary case. A test protects against data loss. A `contract` marker helps a later
  reviewer find it from the rule (`CAP-DOCS-contract-evidence#marker-form`).
- Boundary case. A linked test can fail. An unlinked rule can have a passing test.
  Check the test result separately (`CAP-DOCS-contract-evidence#computed-status`).
  An invalid marker still undergoes validation (`CAP-DOCS-contract-evidence#strict-validation`).
