---
id: MS-external-knowledge
title: Find and reuse external knowledge in development
summary: "Coding agents can find relevant industry terms and practices from a task description, verify their sources and limits, and reuse updated knowledge without generating index files."
status: planned
created_at: 2026-12-28
depends_on: []
proposals:
  - PROP-knowledge-documents
  - PROP-multi-query-search
  - PROP-knowledge-retrieval
  - PROP-knowledge-curation
---

# [MS-external-knowledge] Find and reuse external knowledge in development

## Goal

Help coding agents recognize when an external concept, method, standard, pattern or case applies to a task.
Give the next agent enough evidence to check the claim and its limits even when the user describes only a symptom.
This advances document search in `ARCH-01-introduction-and-goals` §1 item 9, bounded context in §2 and
deterministic execution in §3.

## Exit condition

- Given a report that a character's feet shift after trimming transparent margins, an agent can discover
  the term *trim offset*. The agent can trace a placement calculation to its source and identify which
  assumptions about frame rotation and coordinate origin it needs to check.
- A search across the original symptom, a rewrite and related terminology returns one ranked set of unique
  results within the requested limit. Repeating the search against unchanged inputs gives the same order.
  When a term such as *pivot* has several meanings, the agent can distinguish character placement from
  equipment rotation by topic and follow each meaning to its explanation.
- An agent collecting evidence can update an existing explanation while preserving the original material.
  A later search finds the revision without generating an index file or requiring a separate catalog edit.
- When a source demonstrates linked tooltips, an agent can say what the example establishes and what remains
  open, such as where to return after following a repeated link. The agent checks project decisions separately
  before recommending a behavior.

## Non-goals

- **Scope Excluded**: Replacing raw research materials or treating an external practice as a project decision.
- **Scope Excluded**: Maintaining index files for discovery or search.

## Completion review

Decomposition: pending
Direct proposal work: pending
