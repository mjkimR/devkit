---
id: ADR-devkit-document-priority
title: Make project documents useful during development
summary: "For devkit's product direction, we center devkit-docs and judge SDD and Adaptive by how they use project knowledge, to keep documents useful as work grows, accepting that the preferred format can evolve."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-document-priority] Make project documents useful during development

## 1. Context & Problem Statement

Keeping project documents in order was a major reason the owner started devkit.
Development methods left too much of that work to the reader. Even a well-organized
collection has limited value when the next developer misses the decision it contains.

## 2. Decision Drivers

- Keep growing project knowledge manageable.
- Let people and agents use that knowledge when making a change.
- Minimize the effort of understanding a choice while keeping its evidence easy to retrieve.
- Leave room to learn which formats work in practice.

## 3. Considered Options

- Start with each method's stages. This helps a team follow one process but leaves document management to each method.
- Start with the documents and design each method around their use (selected). The format remains a design question.

## 4. Decision Outcome

The project owner chose the document system as devkit's primary focus because the same
project knowledge should guide development across methods.

- `devkit-docs` is central to how devkit helps people organize and maintain project knowledge.
- SDD and Adaptive serve that goal by bringing relevant documents into actual development decisions.
- For each part of a document, the owner prioritizes the work its reader needs to do.
  Where people make decisions, minimize complexity and make the choice intuitive.
  Where agents work from the material, make it easy to find and apply in the task.
  A single document can serve both purposes.
- The owner is still exploring preferred formats. This decision leaves existing document contracts in force.

The separation of the document system from delivery in `ADR-document-system` §4
and the optional development installation in `ADR-paired-development-installation` §4 still apply.

## 5. Consequences

A new workflow can complete all its stages and still miss the goal if a developer cannot use
the relevant project decision. The simplest presentation for a person may still need precise references for an agent.
Refining formats can require further work. No cost bound was stated.

## 6. Confirmation

Review only. For a proposed change, follow one existing decision from its document
to the point where a developer would use it.
