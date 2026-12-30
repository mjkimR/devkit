---
id: SPEC-knowledge-english-queries
title: Default to two English queries for Knowledge discovery
summary: "Guide agents to search with a neutral English rewrite and a distinct English alternative. Add original wording only when exact matching helps."
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance, CAP-DIST-agent-projections]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-knowledge-english-queries] Default to two English queries for Knowledge discovery

## 1. Problem Statement & Motivation

**Purpose.** Help users asking in any language search Knowledge with two useful formulations of their question.
A verbatim query can contribute a separate vote even when the wording adds no useful signal.
Changing the required pair in `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` requires an ADR before implementation.

## 2. User Stories

- **US-1**: As an agent following `UC-find-the-right-documents`, I want to try different English terms for
  one question while retaining exact phrases when they help identify the subject.

## 3. Non-Goals

- **Scope Excluded**: Runtime, CLI, ranking, translation support, glossaries, caching and curation changes.
  No retrieval quality target or change to discovery authority.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Default pair

- **Given** an open finding within scope and a report in any language, including English
- **When** an agent follows the installed docs or development context or the document enrichment example
- **Then** the first Knowledge search uses a neutral English rewrite and one distinct English alternative
  preserving the question with different terms or perspective, with `--kind knowledge --limit 5 --explain`.
  The full report has no automatic vote.

The user in this task revises the default under `global/intent/english-search` Priority and Left open.
The agent chooses the wording and bears the rewriting effort. Hybrid support stays English-only.

### [AC-02] Useful spelling

- **Given** an exact error, proper name or registered local term
- **When** its spelling helps and the assignment and privacy limits permit it
- **Then** the agent can append just that original fragment as a separate `--query` after both English inputs.
  Otherwise the pair stands alone.

The user's exception narrows the option in `global/intent/english-search` Left open for Knowledge only.

### [AC-03] Role limits

- **Given** installed SDD, Adaptive and Scout guidance
- **When** a delegate needs a finding, including earlier local experiments
- **Then** authorized discovery uses the same pair before broad file searches. Keep early returns,
  known-address and direct-check shortcuts, source checks, gap reporting and the metadata route for decisions.
  Verification alone leaves reuse read-only.

See `global/intent/docs-knowledge` Priority, `CAP-HARN-agent-guidance#knowledge-cue` and
`CAP-DIST-agent-projections#scout-knowledge-discovery`. The project still supplies the generic Scout command.
