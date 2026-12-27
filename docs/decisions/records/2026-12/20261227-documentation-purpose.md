---
id: ADR-documentation-purpose
title: "Choose documentation depth by the work readers need to do"
summary: "For development across methods, we maintain shared knowledge and tune its depth to human decisions and agent lookup to make it usable in real tasks, accepting growth and continued format review."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-devkit-document-priority
  - ADR-devkit-document-depth
---

# [ADR-documentation-purpose] Choose documentation depth by the work readers need to do

## 1. Context & Problem Statement

Keeping project documents in order was a major reason the owner started devkit.
Development methods left too much of that work to the reader. Even a well-organized
collection has limited value when the next developer misses the decision it contains.

During development with devkit, gaps in what agents could learn from the documents
led to more documentation than the project owner expected. A recurring question
is how much an agent should know before opening the code.

## 2. Decision Drivers

- Keep growing project knowledge manageable.
- Let people and agents use that knowledge when making a change.
- Minimize the effort of understanding a choice while keeping its evidence easy to retrieve.
- Leave room to learn which formats work in practice.

- Help an agent understand where a change belongs and why the system works that way.
- Keep the written account useful as the implementation changes.

## 3. Considered Options

### Make project documents useful during development (ADR-devkit-document-priority)

- Start with each method's stages. This helps a team follow one process but leaves document management to each method.
- Start with the documents and design each method around their use (selected). The format remains a design question.

### How much a coding agent should learn from project documents (ADR-devkit-document-depth)

- Explain most of the implementation in documents. Agents can answer more questions
  without reading code, but each change can leave a second account out of date.
- Explain structure and intent and guide agents to the code (selected). Agents still
  read the implementation to understand local details.
- Record only decisions and constraints that code cannot convey. Agents may have to
  reconstruct the structure before they can find the affected code.

## 4. Decision Outcome

### Purpose and readers

- The project owner chose the document system as devkit's primary focus because the same project knowledge
  should guide development across methods. (ADR-devkit-document-priority)
- `devkit-docs` is central to how devkit helps people organize and maintain project knowledge.
  (ADR-devkit-document-priority)
- SDD and Adaptive serve that goal by bringing relevant documents into actual development decisions.
  (ADR-devkit-document-priority)
- For each part of a document, the owner prioritizes the work its reader needs to do. Where people make
  decisions, minimize complexity and make the choice intuitive. Where agents work from the material, make it
  easy to find and apply in the task. A single document can serve both purposes. (ADR-devkit-document-priority)
- The owner is still exploring preferred formats. This decision leaves existing document contracts in force.
  (ADR-devkit-document-priority)
- The separation of the document system from delivery in `ADR-document-system` §4 and the optional development
  installation in `ADR-paired-development-installation` §4 still apply. (ADR-devkit-document-priority)

### Depth and discovery

- The project owner chose a working target for the amount of documentation. (ADR-devkit-document-depth)
- Give a coding agent enough context to understand the overall structure and intent and find the relevant code.
  Expect the agent to read that code for implementation details. (ADR-devkit-document-depth)
- Refine the amount of detail as actual development reveals what agents need. (ADR-devkit-document-depth)
- Keep material that agents need even as the collection grows. Improve how agents find it, for example through
  Scout discovery where the workflow permits it. (ADR-devkit-document-depth)
- Growth can prompt a review for consolidation. Reducing the number or length of documents is optional.
  (ADR-devkit-document-depth)
- The distinction between observable guarantees and local mechanisms still applies under
  `CAP-DOCS-documentation-ownership` §3.1. (ADR-devkit-document-depth)

## 5. Consequences

A new workflow can complete all its stages and still miss the goal if a developer cannot use
the relevant project decision. The simplest presentation for a person may still need precise references for an agent.
Refining formats can require further work. No cost bound was stated.

An agent may need to read both a document and its source. A larger collection takes
effort to maintain and navigate. The owner set no bound on that effort.
The choice of who looks up evidence in SDD remains with the caller under
`ADR-direct-scout-discovery` §4.

## 6. Confirmation

Review only. For a proposed change, follow one existing decision from its document
to the point where a developer would use it.

Review only. For a change to proposal acceptance, can an agent tell why acceptance
matters, which component owns it and where to read the implementation?
If two explanations are combined, can the agent still find the exceptions?
