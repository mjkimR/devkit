---
id: SPEC-efficient-document-lookups
title: Reduce CLI calls and repeated evidence in document lookups
summary: Batch independent choices and graph paths in one process per command. Keep complete evidence rows so filters and retries retain their sources.
status: in-progress
created: 2026-12-29
related_capabilities: [CAP-DOCS-document-lookup]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-efficient-document-lookups] Reduce CLI calls and repeated evidence in document lookups

## 1. Problem Statement & Motivation

Handed off from proposal PROP-efficient-document-lookups on 2026-12-29.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261229-efficient-document-lookups`
- Target Docs Blueprint: `PROP-efficient-document-lookups-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Help agents investigate design questions with fewer CLI calls and less repeated context.
Evaluate batching and shorter output together so Planning can select each improvement independently.
Assumed: An improvement misses the goal if readers lose evidence or spend the savings on follow-up queries.

### 1. Background & Hypothesis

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

## 2. User Stories

- **US-1**: As a planner I can compare several modes and an area in one command without losing their sources or exceptions.
- **US-2**: As a Scout I can trace both directions at once and retry just a failed or incomplete traversal.
  Both extend `UC-find-the-right-documents` steps 1g and 3c.

## 3. Non-Goals

**Scope Excluded**. Leave `list`, `refs`, `show`, dependent `graph detail` reads, matrix queries and bundle loading
unchanged. Exclude a generic command runner, persistent caches, new feature edges, changes to
Scout delegation, automatic selection of design evidence and changes to the authority or
required reading of any source. Ship no compact text or cross-selection table.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Independent answers

- Given an SDD or Adaptive reader with independent requests for one command on unchanged files
- When they pass one nonempty JSON array to `--batch` on choices or ordinary graph paths
- Then one capture yields one answer per position starting at 1, in input order, with each standalone page intact.
  A later invocation reads current evidence. No atomicity across concurrent edits is promised.

For an SDD or Adaptive reader on unchanged inputs, compare every batch item with its standalone
answer in text and JSON. Include duplicates, aliases, empties, modes, repeated paths, package and
global views, history, hidden counts, warnings, offsets, budgets, ordering and detail handles.
Check the unchanged single-query representations separately. Change a source between invocations
and compare against a fresh standalone read, including rejection of a stale handle.

Before editing read `CAP-DOCS-document-lookup#choice-selection`,
`CAP-DOCS-document-lookup#directed-paths`, `CAP-DOCS-document-lookup#match-evidence` and
`ADR-intent-coverage-and-purpose` §4. Distinct reasons, consumers and reachable purposes survive.
A path or purpose confers no authority. Verify that a mode-specific reason never crosses requests.

### [AC-02] Recovery

- Given the fields and bounds of `PROP-efficient-document-lookups-target` §1
- When a request is malformed or an outer selector, page or repeated batch flag is present
- Then exit 2 with `ARGUMENT_INVALID` before any lookup. With valid input, keep failures local and
  return the highest item exit (0 success, 1 strict warning, 2 lookup failure).
  Text uses `[REQUEST: position=1]` headers and stderr advisories with affected positions.
  JSON has results with position, exit_code and data (null for failure), errors and notices with positions.

Put malformed input last and prove that no reader ran. Compare with a valid request containing a
missing seed between successful requests. Include an omitted seed under a visibility filter,
a partial choice, a warning under strict mode, a truncated graph page and an empty final page.
Check the exit, channel, affected positions and remedy in both formats. Under
`CAP-ADV-agent-advisory-protocol` §8 a repeated condition gets one advisory. Verify the
affected set after namespace filtering and keep distinct causes with the same code separate. Retry a single request with
its own filters and offset and expand another request's handle without replaying its neighbors.
Read `CAP-DOCS-document-lookup#explanation-arguments`, `CAP-DOCS-document-lookup#partial-selection`,
`CAP-DOCS-document-lookup#path-continuation` and `ARCH-08-1-agent-output` §§3–7 first.

### [AC-03] Recoverable evidence

- Given exact passage text, match evidence and distinct consumers or purposes
- When a caller filters whole choice and match rows or requests a later page
- Then those rows remain byte-equivalent to standalone output with zero external table references.

Planning tested the compact option by expanding the replay, checking quoted values and reference
lookalikes, then filtering and asking readers to verify applicability, sources and exceptions.
`MAT-lookup-replay` records the failure under filtering. Carry the preservation requirement forward.
For full text compare the exact passages, statuses, bases, distinct routes, scopes and source locations
on each page against standalone rows. Include no repeats, partial results and a separate retry.
A page needs no previous answer to decode it. Keep verification of decisive originals under
`ADR-direct-scout-discovery` §4 wherever it applies. Keep Adaptive discretion and the
[format choice](../../../docs/direction/intents/documents/documents-in-development.md#left-open).

### [AC-04] Measured benefit

- Given the 12 selections and 10 traversals of `MAT-lookup-replay`
- When each workload runs in two reversed pairs both with and without explicit warm-up on the same head
- Then each command saves a positive median time in each condition with identical answers and zero extra retries.

`MAT-lookup-replay` reports the four paired choice configurations and the two graph configurations,
including overhead, output before and after filtering, reader accuracy, retries and tool calls.
Repeat its Development check for the retained options on one head with unchanged sources.
Include startup and preparation. Report fresh starts without and with an explicit warm-up separately. Keep independent
Scout assignments constant and distinguish serial work from elapsed time when work overlaps.
Require a positive median paired time saving per command in both conditions with equivalent
evidence and no additional retry. A smaller output alone cannot pass.

## 5. Planning evidence

### 2. Planning decisions

**Keep batching for each command.** In `MAT-lookup-replay`, ten directed traversals took
16.2–16.3 seconds separately and 3.7–3.9 seconds in one process. Twelve choice selections took
20.3–21.2 seconds separately and 4.7–5.0 seconds in one process. Every answer matched its
standalone counterpart. These are measurements of a prototype. Confirm both commands
independently with the shipping interface before release.

**Share only the source read within a batch.** One read saved another 0.85–0.93 seconds for
paths and 1.62–1.85 seconds for choices in the paired runs. Keep each selection, traversal,
diagnostic and page independent. Read again on the next invocation.

**Keep complete evidence on each row.** With page tables the replay cut 266,971 bytes to
150,501. A filter retaining whole choice and match rows removed the definitions of 448 references.
Both readers still needed original clauses for exceptions. A shared table saved another
13,378 bytes across selections but also made one selection depend on the others.
Drop both encodings. Reconsider only with evidence that filtered rows remain independently usable.

#### Alternatives compared by Planning

| Option | Benefit and cost | Disposition |
| --- | --- | --- |
| Minimal change, keep shell loops | No new input. Every question still pays startup. | Retain as the standalone fallback and measurement control. |
| Repeat individual option flags | Short for similar seeds. Without boundaries a repeated path can belong to the wrong mode, and direction and page settings become ambiguous. | Keep existing flag semantics. |
| One process, one read per request | Removes most startup time with straightforward isolation. Repeats the measured source read. | Use as a control for cross-request leakage. |
| Target structure, one typed batch per command | Pay for decoding once. Reuse the existing reader with request-local selection and rendering. No second source of lookup rules. | Select for both workloads, subject to the delivery check below. |

The stated driver is less work to reach usable evidence. A caller can switch back to ordinary
flags without migrating data. No decision changes the authority of a passage or how Scouts work.
The choices are local to these two interfaces and require no new decision record.

### 3. Proposed Design & Impact

Use `--batch` with one ordered JSON array on either existing command. Each object describes
one selection or one directed traversal. To inspect both directions, give two objects in the
desired order. Keep one workspace, output format and strictness setting per invocation.
See `PROP-efficient-document-lookups-target` for the input, result and recovery contracts.

An agent can compare two modes with an area, or trace five rules in both directions.
It can then request one more page or open one handle separately. It still decides which evidence
to follow. See the [document-use priority](../../../docs/direction/intents/documents/documents-in-development.md#priority)
and `ADR-direct-scout-discovery` §4. Original clauses and consumer exceptions still cost a read.
A command that already fits in one shell call need not reduce model turns.

### 4. Lifecycle & Retirement Criteria

Keep only commands that pass [AC-01] through [AC-04] for their workload. If preparation,
answer separation or repairs consume the measured gain, retain ordinary calls for the affected
command and report the failed comparison before widening scope. If neither qualifies,
keep the existing commands. No index state survives the invocation.
