---
title: Use project documents to guide development
summary: "Read when deciding how much detail to document, what agents should find in code and how devkit-docs, SDD or Adaptive should help people use project knowledge."
---

# Use project documents to guide development

Subject: document-use
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-document-priority` §4 records the project owner's purpose for devkit-docs and both development methods. `ADR-devkit-document-depth` §4 sets the working target for coding agents.

## Situation

A designer is deciding what a document format or a development method should help a person or agent do.
An author is deciding how much an agent should learn from the documents before opening the code.

## Priority

Keep project knowledge manageable and useful in development. Fit each part to its reader's task.
Make human decisions intuitive with as little complexity as possible. Make information easy for agents
to find and apply in their work.

Explain the overall structure and intent so an agent can find the relevant code.
Expect the agent to read that code for implementation details. Keep useful material
as the collection grows and help agents find it. No bound was stated on the effort
to read, maintain or refine it.

## Left open

Refine the level of detail through use. Growth can prompt a review for consolidation
without a reduction target. The format and the way SDD and Adaptive draw on it remain
open within existing contracts. Scout discovery is one option where permitted.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples include treating a workflow's paperwork as the sole purpose of project
documentation or dropping needed information to meet a size target.

## Examples

- Ordinary case. A proposal explains the effect of a choice in plain language.
  An agent can follow its references to the exact rules needed for implementation (`ADR-devkit-document-priority` §4).
- Boundary case. An agent can read the order of internal helper calls in the code.
  If that order determines which result a caller receives, keep the precedence rule
  discoverable in the documents (`CAP-DOCS-documentation-ownership` §3.1).
