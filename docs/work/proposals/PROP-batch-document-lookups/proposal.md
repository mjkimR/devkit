---
id: PROP-batch-document-lookups
title: Batch independent document lookups during design
summary: "Let agents run several independent choices queries or graph traversals in one CLI invocation while retaining a separate answer for each request."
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

# [PROP-batch-document-lookups] Batch independent document lookups during design

**Purpose.** Help agents make fewer CLI calls when they already know which documents to investigate.
Assumed: Start with independent `docs choices` and `docs graph paths` queries.
Assumed: A batch misses the goal if agents must repeat the work to recover a missing result or understand which evidence applies.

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

## 2. Technical Spike Questions

- Can the existing commands express these groups concisely while preserving the association between each
  selector and its mode, and between each graph seed and its direction?
- How should a caller identify one failed or truncated request and retry just that request? Compare a
  malformed batch with a valid batch containing a missing document or an incomplete choice.
- Does one process suffice, or does sharing a read of the index materially improve elapsed time? Measure
  before introducing shared state. Check namespace visibility and changes between invocations.

## 3. Proposed Design & Impact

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
are in `PROP-batch-document-lookups-target`.

## Acceptance Criteria

### [AC-01] Independent answers

On unchanged sources, compare each result with its standalone invocation under `CAP-DOCS-document-lookup`
§§3.10–3.11, including duplicates, empty results, scopes, order, warnings, pagination and graph handles.
A reason that applies in one mode must stay attached to that mode.

### [AC-02] Recovery

Exercise a missing seed alongside valid seeds, a partial choice and a truncated page.
A reader can locate each problem, retain usable answers and continue only the affected request.
Check text and JSON, including strict warning behavior.

### [AC-03] Measured benefit

Run each of the two timed groups in one process apiece. Compare cold and warm runs with the original
loops on the same checkout. Include startup, input preparation, output bytes, filtering, retries and
time until usable evidence reaches the caller. Count model tool calls separately.

## Non-Goals

Leave `list`, `refs`, `show`, dependent `graph detail` reads and bundle loading unchanged. Exclude arbitrary
command execution, a persistent service, changes to Scout delegation and automatic selection of design evidence.
The output experiment in `PROP-compact-choice-evidence` has its own evaluation. Neither change requires the other.

## 4. Lifecycle & Retirement Criteria

Keep an extension only where representative groups reliably finish sooner with equivalent evidence and a
practical retry path. Drop an input form if building or unpacking it consumes the savings. If only one
command benefits, narrow the proposal to that command. Keep the existing shell workflow if neither qualifies.
