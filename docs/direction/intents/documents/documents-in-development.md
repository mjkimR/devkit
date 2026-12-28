---
title: Use project documents to guide development
summary: "Read when deciding how much to document, how to keep indexes and other data current, how agents use the source in SDD or Adaptive and what the viewer should make easy for people to read."
---

# Use project documents to guide development

Subject: document-use
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-documentation-purpose` §4 records the project owner's purpose for devkit-docs and both development methods, including the working target for coding agents. The project owner chose one maintained source per fact, with the CLI helping agents and the viewer helping people read across sources. The owner wants to minimize recurring agent edits to files that quickly go out of date, such as document indexes. The owner gave agent readability priority in source documents and chose the viewer for human reading comfort.

## Situation

A designer is deciding what a document format or a development method should help a person or agent do.
A designer is deciding how to keep information current as source documents change.
An author is deciding how much an agent should learn from the documents before opening the code.
A reader needs facts that belong to several documents. A layout that helps a person
scan them can make the source harder for an agent to use.

## Priority

Keep project knowledge manageable and useful in development. Fit each part to its reader's task.
Make human decisions intuitive with as little complexity as possible. Make information easy for agents
to find and apply in their work.

Maintain each fact in one place. Help agents bring related material together through
the CLI and help people do the same through the viewer.

Wherever possible, avoid making agents repeatedly update files that quickly go out of date.
When tools can derive the information from current sources, have them do so automatically.

When reading needs differ, favor the agent in the source documents. Use the viewer
to make the same material easy for people to read. Keep choices people must make
clear wherever they encounter them.

Explain the overall structure and intent so an agent can find the relevant code.
Expect the agent to read that code for implementation details. Keep useful material
as the collection grows and help agents find it. No bound was stated on the effort
to read, maintain or refine it.

## Left open

Refine the level of detail through use. Growth can prompt a review for consolidation
without a reduction target. The format and the way SDD and Adaptive draw on it remain
open within existing contracts. Scout discovery is one option where permitted.
A brief summary can point to the source (`CAP-DOCS-documentation-ownership#orientation`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples include treating a workflow's paperwork as the sole purpose of project
documentation, dropping needed information to meet a size target or maintaining
two independent definitions of a rule for reading convenience.

## Examples

- Ordinary case. An agent follows a rule ID with `devkit docs show`. A person follows
  the reference in the viewer. Both reach the same definition
  (`CAP-DOCS-documentation-ownership#unique-authority`).
- After adding or moving a document, an agent can run `devkit docs list` to see the
  current index without editing a separate index file
  (`CAP-DOCS-document-lookup`, `CAP-DOCS-document-model#built-per-load`).
- A person wants related rules grouped for reading. Present that grouping in the
  viewer while keeping stable rule IDs and references in the source
  (`CAP-VIEW-repository-viewer`, `CAP-DOCS-document-lookup`).
- Boundary case. An agent can read the order of internal helper calls in the code.
  If that order determines which result a caller receives, keep the precedence rule
  discoverable in the documents (`CAP-DOCS-documentation-ownership` §3.1).
