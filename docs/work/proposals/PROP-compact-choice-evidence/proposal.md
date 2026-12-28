---
id: PROP-compact-choice-evidence
title: Reduce repeated evidence in docs choices output
summary: "Evaluate whether sharing repeated evidence within a page of docs choices can reduce what agents read while preserving every reason a passage applies."
status: draft
created_at: 2026-12-29
target_area: behavior/capabilities/documents/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/reference/development/reference/docs.md
    - packages/devkit-docs/src/devkit_docs/features/documents/cli/
    - packages/devkit-docs/tests/unit/features/documents/
    - packages/devkit-docs/tests/integration/features/documents/
    - packages/devkit-docs/tests/e2e/features/documents/
  excludes:
    - packages/devkit-development/
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-compact-choice-evidence] Reduce repeated evidence in docs choices output

**Purpose.** Reduce the duplicate context agents read during design and measure the CLI calls it takes to reach a decision.
Assumed: Start with repeated evidence in `devkit docs choices` text output.
Assumed: A shorter answer misses the goal if agents lose evidence or spend the savings on follow-up queries.

## 1. Background & Hypothesis

`MAT-choice-output-measurement` covers two Planning workers on 2026-12-28.
Exact repeated lines of at least 20 bytes accounted for 4.7% and 5.3% of their recorded execution output.
The workers already shortened some results with `head`, `cut` or `tail`. A line can also carry a new clause
alongside a repeated `basis` or `route` value, so comparing whole lines misses that repetition.

Sharing repeated fields across complete `CHOICE` and `MATCH` rows within each recorded response saved
1,267 bytes for the first worker (0.31% of its execution output) and zero for the second.
The comparison left partial rows and all other output untouched.

At revision `7fca56071`, five unfiltered queries with matches produced 34–60% fewer UTF-8 bytes when the
experiment stored repeated values once per page. The count includes the table of values. Every page expanded
back to the original bytes. Two empty results stayed at 49 bytes each. The question for Planning is whether agents
can read the evidence they need with less cropping. Savings across a full design task remain unproven.

## 2. Technical Spike Questions

- Can an agent trace each passage to the right scope and source as reliably when several rows share evidence?
- Does a shorter page reduce the total output an agent receives after filtering, pagination and follow-up reads?
- When a page has few repeats, does the extra notation cost more than it saves?

## 3. Proposed Design & Impact

Compare the existing text format with a self-contained alternative. For example, run
`uv run devkit docs choices --owner CAP-DOCS-document-lookup --mode adaptive`. If several rows give the same
basis, print that basis once and point each row to it. Keep distinct routes visible even when they share a basis.
Leave the notation and selection of the alternative open for Planning.

Check each page independently against `CAP-DOCS-document-lookup` §3.11. Recover the exact clauses, sources,
scopes, statuses and every reason for each match. Preserve row order, pagination, warnings and exit status.
Test empty pages, partial results, quoted values and text that resembles a reference. Keep the default
output and JSON contracts intact.

Keep the initial queries and process count the same when comparing formats. Measure any extra reads
that each format prompts. Evaluate process startup savings separately in `PROP-batch-document-lookups`.

Use the same design questions with both formats. Ask each reader which choice applies, where it came from and
which exceptions still need checking. Compare answers against the originals. Count all resulting CLI calls and
bytes the reader receives, including retries after filtering. A lookup supplies evidence. The caller still
checks the decisive sources under `ADR-direct-scout-discovery` §4. The
[document-use priority](../../../direction/intents/documents/documents-in-development.md#priority)
keeps one maintained source for each fact.

## Non-Goals

Exclude changes to choice selection, authority, required reading and session management. Keep the experiment
within one response, without a shared cache or a new context service.

## 4. Lifecycle & Retirement Criteria

Advance only if representative design tasks show a net reduction with equally accurate answers and complete
evidence. Keep the current output if filters already remove the benefit, extra calls erase it, or readers
misapply a choice. Retire the alternative if a reader cannot recover the evidence from the page alone.
