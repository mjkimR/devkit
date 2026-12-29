---
id: PROP-efficient-document-lookups
title: Reduce CLI calls and repeated evidence in document lookups
summary: "Evaluate batching independent document queries and sharing repeated evidence in choices output. Measure each change separately and together against the same design tasks."
status: reviewing
created_at: 2026-12-29
target_area: behavior/capabilities/documents/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/behavior/usecases/documents/UC-find-the-right-documents.md
    - docs/reference/development/reference/docs.md
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/tests/unit/features/documents/
    - packages/devkit-docs/tests/integration/features/documents/
    - packages/devkit-docs/tests/e2e/features/documents/
  excludes:
    - packages/devkit-development/
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-efficient-document-lookups] Reduce CLI calls and repeated evidence in document lookups

**Purpose.** Help agents investigate design questions with fewer CLI calls and less repeated context.
Evaluate batching and shorter output together so Planning can select each improvement independently.
Assumed: An improvement misses the goal if readers lose evidence or spend the savings on follow-up queries.

## 1. Background & Hypothesis

A planner tracing five rules in both directions knows all ten questions up front. A shell loop can issue
them in one tool call, but it starts the CLI ten times. The next question, which hop to inspect with
`graph detail`, depends on the answers and belongs in a later call.

The two Planning workers in `MAT-choice-output-measurement` made an estimated 107 discovery invocations
across 35 tool calls, including help. Grouping only independent requests to the same command within each
tool call gives the following estimates.

| Worker | Recorded command estimate | Batch choices | Also batch graph paths |
| --- | ---: | ---: | ---: |
| Multi-query search | 44 | 36 | 28 |
| Knowledge documents | 63 | 52 | 43 |

The two commands account for 36 avoidable process starts in this sample. A local replay of the second
worker's 12 choice queries and 10 traversals saved roughly 15–21 seconds across the two groups per run,
allowing for startup. The experiment reused a Python process. A shipping interface still needs measurement.
Scout work can overlap the caller's work, and both groups already ran inside shell loops. Model turns,
token spend and elapsed time for the complete design task may barely change.

Output size is a separate cost. In the same study, exact repeated lines accounted for 4.7% and 5.3%
of recorded execution output. Sharing repeated fields within each unfiltered `docs choices` response
cut the replayed query sets by 41% and 43%. The workers already cropped output with `head`, `cut` or
`tail`. Applying the same technique only to complete visible rows saved 0.31% and 0% of all execution
output. Sharing across queries in one response remains unmeasured. A useful format could let readers
keep more evidence within their existing budget.

## 2. Technical Spike Questions

- Can the existing commands express these groups concisely while preserving the association between each
  selector and its mode, and between each graph seed and its direction?
- How should a caller identify one failed or truncated request and retry just that request? Compare a
  malformed batch with a valid batch containing a missing document or an incomplete choice.
- Does one process suffice, or does sharing a read of the index materially improve elapsed time? Measure
  before introducing shared state. Check namespace visibility and changes between invocations.
- When does sharing repeated evidence across selections save more than sharing within each selection?
  Can the reader still trace a filtered result to the right source, mode and exception?

## 3. Proposed Design & Impact

### Batch independent lookups

Extend the two existing read commands with the same principle. The caller supplies independent questions
and gets an ordered result for each. Keep each invocation within one command and workspace. Leave final
flag names and serialization to Planning.

| Command | Candidate input | What the reader can do |
| --- | --- | --- |
| `docs graph paths` | Several seeds and both directions at depth one | Follow incoming citations and outgoing links separately for each rule. Open a returned handle later. |
| `docs choices` | An ordered list of selections, each with its own options | Compare the same owner in SDD and Adaptive alongside a subject or area query. Keep the evidence for each selection distinct. |

Start the spike with the five graph seeds in the measurement. Then replay the mixed choice selections.
Retain current single-query behavior, including the existing meaning of repeated `--path` within one choice.
Use the existing document use cases. Avoid new feature dependencies. The proposed contracts and test cases
are in `PROP-efficient-document-lookups-target`.

### Share repeated evidence in choices text

Compare the current text with an optional format that prints each repeated `basis` or `route` value
once and points the matching rows to it. Start with one result page. If choice batching is retained,
compare one table per selection with one table for the whole response. Identical wording can apply in
different scopes. Share only the text and keep every relationship between a selection and its evidence.

For example, two owners can cite the same basis through different routes. A reader must be able to
follow each route, identify the relevant exception and retry either query without the other response.
Keep the default single-query output and the JSON contract intact. Leave notation open for Planning.
Follow the [document-use priority](../../../direction/intents/documents/documents-in-development.md#priority)
and verify original sources under `ADR-direct-scout-discovery` §4.

## Acceptance Criteria

### [AC-01] Independent answers

On unchanged sources, compare each result with its standalone invocation under `CAP-DOCS-document-lookup`
§§3.10–3.11, including duplicates, empty results, scopes, order, warnings, pagination and graph handles.
A reason that applies in one mode must stay attached to that mode.

### [AC-02] Recovery

Exercise a missing seed alongside valid seeds, a partial choice and a truncated page.
A reader can locate each problem, retain usable answers and continue only the affected request.
Check text and JSON, including strict warning behavior.

### [AC-03] Recoverable evidence

Expand the compact text and compare it with the complete original rows, preserving exact passages,
statuses, basis, distinct routes and source locations. Test quoted values, strings resembling references,
few or no repeats, partial results and separate retries. No page may require a previous response to decode it.

### [AC-04] Measured benefit

Replay the same questions and sources in four configurations. Use existing output and separate processes
as the baseline. Vary only process grouping, only text format, then both. For graph traversal compare
only separate and grouped requests. Repeat cold and warm runs, including startup and input preparation.

Record CLI invocations, elapsed time to usable evidence, bytes before and after filtering, table overhead,
retries and model tool calls separately. Ask readers which choice applies, which source supports it and
which exceptions remain. Compare their answers with the originals. Keep Scout assignments consistent
and account for concurrent work when interpreting elapsed time.

## Non-Goals

Leave `list`, `refs`, `show`, dependent `graph detail` reads and bundle loading unchanged. Exclude a generic
command runner, persistent caches, changes to Scout delegation, automatic selection of design evidence
and changes to the authority or required reading of any source.

## 4. Lifecycle & Retirement Criteria

Planning records an independent outcome for each option using `MAT-choice-output-measurement` as the baseline.

| Option | Keep when | Drop when |
| --- | --- | --- |
| Batching, assessed per command | Representative groups finish sooner with equivalent results and straightforward retries. | Preparing requests or separating answers consumes the savings. |
| Compact choice text | Agents receive fewer bytes or retain more complete evidence at the same budget with equally accurate answers. | Filters separate references from their definitions, readers misapply a choice or extra reads erase the benefit. |
| Sharing across selections | Both choice options qualify and sharing adds measurable value over separate tables. | A result depends on another page or loses attribution. |

If no option qualifies, retain the current commands and formats. Carry only selected changes into the spec.
