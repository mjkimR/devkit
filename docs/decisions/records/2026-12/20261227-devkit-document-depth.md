---
id: ADR-devkit-document-depth
title: How much a coding agent should learn from project documents
summary: "For coding agents making a change, we use documents to explain structure and intent and point to the relevant code, accepting source reads for implementation details and refining the balance through use."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-document-depth] How much a coding agent should learn from project documents

## 1. Context & Problem Statement

During development with devkit, gaps in what agents could learn from the documents
led to more documentation than the project owner expected. A recurring question
is how much an agent should know before opening the code.

## 2. Decision Drivers

- Help an agent understand where a change belongs and why the system works that way.
- Keep the written account useful as the implementation changes.

## 3. Considered Options

- Explain most of the implementation in documents. Agents can answer more questions
  without reading code, but each change can leave a second account out of date.
- Explain structure and intent and guide agents to the code (selected). Agents still
  read the implementation to understand local details.
- Record only decisions and constraints that code cannot convey. Agents may have to
  reconstruct the structure before they can find the affected code.

## 4. Decision Outcome

The project owner chose a working target for the amount of documentation.

- Give a coding agent enough context to understand the overall structure and intent
  and find the relevant code. Expect the agent to read that code for implementation details.
- Refine the amount of detail as actual development reveals what agents need.
- Keep material that agents need even as the collection grows. Improve how agents
  find it, for example through Scout discovery where the workflow permits it.
- Growth can prompt a review for consolidation. Reducing the number or length of
  documents is optional.

This refines the goal in `ADR-devkit-document-priority` §4. The responsibilities in
`CAP-DOCS-documentation-ownership` §3.1 still apply, including the distinction
between an observable guarantee and a local mechanism.

## 5. Consequences

An agent may need to read both a document and its source. A larger collection takes
effort to maintain and navigate. The owner set no bound on that effort.
The choice of who looks up evidence in SDD remains with the caller under
`ADR-direct-scout-discovery` §4.

## 6. Confirmation

Review only. For a change to proposal acceptance, can an agent tell why acceptance
matters, which component owns it and where to read the implementation?
If two explanations are combined, can the agent still find the exceptions?
