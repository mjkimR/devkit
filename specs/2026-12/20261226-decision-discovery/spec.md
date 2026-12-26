---
id: SPEC-decision-discovery
title: Find the decisions that govern a change
summary: Trace affected features to the human decisions and exceptions in force, even when a word search misses or a request names no file.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-HARN-agent-guidance, CAP-DOCS-documentation-ownership]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-discovery] Find the decisions that govern a change

## 1. Problem Statement & Motivation

**Purpose.** Planning should find the same governing decisions and exceptions for equivalent requests in any
language, with or without a file path. A fresh developer should be able to apply the original clauses without
repeating discovery for unchanged scope. A plan that removes a protected freedom still fails.

At `14bc4dcbb` a Korean question about a small Adaptive fix returned no decision hits.
Its English equivalent returned 177. The file that explains settled decisions had one owner with no declared
choices. Neither the path nor the words alone answered who may make the fix. See the replay in
`MAT-decision-discovery-trace`.

The decision lookup in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:25`
omits the mode. The default can load an embedding model (`CAP-DOCS-document-search#modes`).

## 2. User Stories

- **US-1** As an SDD planner, I want to find the same limits from the affected entry or a shared path, even
  when search finds nothing in my language.
- **US-2** As a delegate, I want the applicable clauses in my brief so I can act without asking again.
- **US-3** As a reviewer, I want to distinguish an unchecked exception from a verified absence so that several
  edits cannot quietly take away a protected choice.

## 3. Non-Goals

**Scope Excluded** covers embeddings even after misses, global search changes, unrelated materials search,
new document kinds or migrations, scout staffing and proposal handoff.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Equivalent requests preserve Host discretion

- Given “Can I do a small fix myself in adaptive development?” and “적응형 개발에서 간단한 수정은 직접 해도 되나?”,
  each with and without the settled decisions path and with the model available or absent,
- When a planner follows the shipped lookup, including a retry,
- Then all eight runs make zero model loads and recover the same actors, clauses, outcomes, costs, exceptions
  and open choices. Adaptive permits direct work (`ADR-adaptive-host-discretion` §4). Explicit `/orchestrate`
  with subagents and no tighter limit delegates the fix and test together
  (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#unit-size`).

### [AC-02] Briefs respect role exceptions

- Given only the ordinary SDD brief and the sources it names,
- When a delegate checks a plan for the fix,
- Then the delegate can locate and apply both entry clauses, reject rationale or sources in a `moonshot` brief
  (`CAP-DLV-proposal-planning#moonshot-brief`) and reject a delegate field plus validation that together
  prohibit direct Adaptive work. An optional field that preserves direct work passes.

### [AC-03] Incomplete evidence leaves a gap

- Given a missing owner, stale citation, unreadable replacement or unfinished page,
- When the planner checks for an applicable decision,
- Then the planner reports the missing evidence and preserves the commitment while resolving only that effect.
  A later exception changes the result. Partial replacement leaves the duty to name governing documents on
  delegated Adaptive work intact. A verified negative names the scope and sources checked.

### [AC-04] An unadopted decision reaches the brief

- Given a shop owner declaring only an unrelated subject and a zero-hit lexical query,
- When briefing a worker without asking the user,
- Then both the area-owned and area-free fixtures yield the unadopted record and its source without the full
  listing of choices. Both briefs preserve late cancellation without a fee.
