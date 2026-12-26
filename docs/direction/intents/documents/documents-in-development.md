---
title: Use project documents to guide development
summary: "Read when a change to devkit-docs, SDD or Adaptive affects how people organize project knowledge or use it during development."
---

# Use project documents to guide development

Subject: document-use
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-document-priority` §4 records the project owner's purpose for devkit-docs and both development methods.

## Situation

A designer is deciding what a document format or a development method should help a person or agent do.

## Priority

Keep project knowledge manageable and useful in development. Fit each part to its reader's task.
Make human decisions intuitive with as little complexity as possible. Make information easy for agents
to find and apply in their work. Formats can evolve, with no bound stated on refinement effort.

## Left open

The format and the way SDD and Adaptive draw on it remain open within existing contracts.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Treating a workflow's paperwork as the sole purpose of project documentation would cross that line.

## Examples

- Ordinary case. A proposal explains the effect of a choice in plain language.
  An agent can follow its references to the exact rules needed for implementation (`ADR-devkit-document-priority` §4).
- Boundary case. Shortening the explanation removes the only way for an agent to locate an exception.
  Keep the exception reachable when simplifying the text (`ADR-devkit-document-priority` §4).
