---
id: PROP-knowledge-curation
title: Collect and apply external knowledge during development
summary: "Guide agents to reuse and refresh sourced knowledge while preserving the boundary between external evidence and project decisions."
status: reviewing
created_at: 2026-12-28
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
depends_on: [SPEC-knowledge-retrieval]
boundaries:
  owns:
    - docs/behavior/capabilities/delivery/
    - docs/behavior/capabilities/harness/
    - docs/behavior/capabilities/documents/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-docs/tests/integration/bundles/docs/
  excludes:
    - packages/devkit-dist/src/devkit_dist/features/search/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-knowledge-curation] Collect and apply external knowledge during development

**Purpose.** Coding agents should actively find and use external terminology, methods and patterns when a task calls for them.
They should turn useful research into knowledge another agent can find from a differently worded question.
Assumed: Reuse fails if the next agent cannot tell which behavior a source demonstrates and which choices belong to the project.

## 1. Background & Hypothesis

Adaptive development directs agents to reuse supplied evidence and seek reliable references for open choices
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/adaptive-dev.md:22-23`).
An SDD Scout uses external material only when assigned that question
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md:33-36`).
A research report can already survive as a material under `CAP-DLV-deep-research` §1.
An agent facing a symptom can still miss that report if it knows neither the investigation nor its terminology.

Hypothesis: A short prompt at the point of uncertainty helps agents reuse evidence across tasks without loading
a catalog into every conversation.

## 2. Technical Spike Questions

- How can agents in Planning, Scout assignments and Adaptive development search and apply Knowledge without an
  explicit skill invocation when they encounter unfamiliar terms, design alternatives, patterns or error symptoms?
  How can they keep this search separate from looking up settled project decisions?
  When curation exceeds Planning's write scope, how should agents pass the candidate and its sources to a later
  task authorized to make the change?
- Should a standalone `/knowledge` skill let users collect external sources on a chosen topic, organize existing
  Materials and refresh stale Knowledge? How would its role and outputs differ from those of `/deep-research`?
- Should the docs bundle provide shared `knowledge-writing` and `knowledge-usage` instructions with only a short
  cue in the default docs context? Could the former cover type selection, duplicate prevention, sources and
  limits, updates and repeat searches to verify discoverability? Could the latter cover query rewriting,
  expansion and checking claims against sources?
- Which cues help agents investigate unfamiliar terms and symptoms while leaving routine edits alone?
- When a cited version changes, what evidence lets a reader reuse an unaffected claim and isolate the part to refresh?

## 3. Proposed Design & Impact

Use the retrieval interfaces proposed by `SPEC-knowledge-retrieval`. Put a short discovery cue in docs context.
Keep the detailed procedure available on demand to both SDD and Adaptive agents.

1. **Identify the question.** Look for external knowledge when interpreting unfamiliar vocabulary, investigating
   a symptom, comparing methods or checking a proposed pattern. Reuse applicable evidence already in the brief.
   For settled project decisions, follow owners, links and original clauses under `ADR-direct-scout-discovery` §4
   and `CAP-HARN-agent-guidance#supplementary-search`. Keep keyword and embedding search out of that lookup,
   including retries.
2. **Search from the symptom.** Keep the original wording alongside an English rewrite that preserves uncertainty.
   Use topic vocabulary to distinguish meanings. Let the CLI expand terms and return a single bounded result set.
   For example, test the character placement sense of *pivot* without assuming it caused the movement.

   ```sh
   devkit docs search "여백을 자르면 발이 흔들린다" \
     --query "character feet shift after trimming transparent sprite margins" \
     --kind knowledge --limit 5
   devkit docs terms pivot --topic animation
   ```

3. **Check applicability.** Open the relevant entry and follow the claim to its source section.
   Compare version, assumptions and exceptions with the task. For example, a placement calculation for an
   unrotated frame with a top-left origin needs another check before use with a rotated frame.
   Cite the supported observation, its limits and the project clause governing adoption separately.
4. **Investigate gaps.** For missing, contradictory or stale evidence, name the unresolved claim.
   If the task permits further investigation, check the relevant primary source and record its version or date.
   Otherwise report the gap and continue independent work. Preserve distinct findings when their conditions differ.
5. **Curate within scope.** Keep original materials and cite existing `MAT-<slug>` records.
   Leave one-off measurements there. For reusable findings, check the existing topic and sense first.
   Update the matching explanation, add a short topic glossary entry or write a standalone `KN-<slug>` page
   when examples and limits need space. Tie each claim to its evidence. Refresh only the affected claims.
   A read-only agent returns the candidate and source to the caller without writing.
6. **Verify reuse.** Search again with another formulation. Follow the resulting entry back to its evidence.
   A correction should be discoverable without maintaining or generating an index file.

In SDD, carry applicable evidence into the existing Planning or Development record within its write scope.
In Adaptive development, use the finding in the current iteration and preserve its existing record policy.

## Non-Goals

- **Scope Excluded**: Changing project authority, granting research or write access, or starting or suggesting
  the explicit research entry automatically.
- **Scope Excluded**: Requiring searches on unrelated edits, converting the materials archive in bulk,
  implementing retrieval commands or defining the document schema.

## 4. Lifecycle & Retirement Criteria

Evaluate both approaches against the same tasks after the retrieval prerequisite lands.
If the cue leads agents to treat an example as project policy, revise the guidance before adoption.
Removing the cue leaves curated pages and original materials available to their readers.

## Acceptance Criteria

### [AC-01] Find a term from an unfamiliar symptom

Given the sprite report in §3, when an agent investigates the movement, then its queries retain the reported
symptom and it finds the trim offset explanation. It checks the source's coordinate assumptions.
A spelling-only edit requires no search or catalog read.

### [AC-02] Separate observations from project decisions

Given a source demonstrating linked tooltips, when the same link occurs twice, then the agent identifies
which occurrence receives focus on return as a separate question. It looks for the project rule through
the owners under `ADR-direct-scout-discovery` §4. A missing rule remains an open choice.

### [AC-03] Reuse a correction in a fresh task

Given conflicting source versions, when an authorized agent corrects the applicable explanation, then
a second agent finds the revision under different wording and can verify both version boundaries.
The original material survives. No duplicate explanation or index file appears.
With read-only scope, the first agent reports the proposed correction and leaves the files unchanged.
