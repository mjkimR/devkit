---
id: SPEC-code-sweep-checklists
title: Expand code-sweep checklists for list-detail separation and sweep findings
summary: "Extend seven code-sweep checklists to distinguish list and detail costs and catch test and documentation failures supported by prior sweeps."
status: in-progress
created: 2026-12-12
related_capabilities: [CAP-DLV-maintenance-sweep]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-code-sweep-checklists] Expand code-sweep checklists for list-detail separation and sweep findings

## 1. Problem Statement & Motivation

Handed off from proposal PROP-code-sweep-checklists on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-code-sweep-checklists`

A list of jobs carries the full log for each job. The operator chooses one by status, then reads its log.
The performance checklist asks about fetching fewer fields, the CLI checklist about output bytes and the MCP
checklist about both oversized replies and fragmented tools. None asks whether the task needs one log or all
of them. That distinction changes the recommendation. An export that needs every log would gain a round trip
per job from the same split.

`MAT-code-sweep-checklist-evidence` shows how historical sweeps caught tests that still passed after their protection disappeared and edits that broke
a consumer of documentation. The hypothesis is that short, evidence-based prompts in the selected area can
distinguish these cases without making an agent load another reference. Historical examples establish useful
review cases. They establish neither a miss rate nor a speedup.

## 2. User Stories

- **US-1** As a reviewer selecting a single area in `UC-run-a-maintenance-sweep`, I want to tell when detail
  retrieval would save work and when it would force a caller to fetch every item again.
- **US-2** As a maintainer, I want evidence that a passing test lost protection or that its placement wastes work.
- **US-3** As a documentation owner, I want to see the misleading claim or the dependency a proposed cut would break.

## 3. Non-Goals

- **Scope Excluded** Changes to the router, cleanup, area inventory, reporting, coverage or application protocol,
  runtime queries, CLI or MCP interfaces, package boundaries, subagents, workflow tooling and accepted decisions.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Account for the entire list task
- **Given** a caller choosing one log by status and an export reading every log
- **When** performance, MCP or CLI runs alone
- **Then** each checks the fields used, existing concise paths and optional keyed retrieval for selection.
  Each retains bulk access for the export and protects access controls, order, pagination and errors.
  A changed default, schema or output remains a contract change with affected callers or unknown published use,
  even with a fallback. Payload size alone proves no speedup.

### [AC-02] Distinguish private projection from forced retrieval
- **Given** a serializer building unused bodies or a client fetching all bodies to filter
- **When** reviewing performance or MCP respectively
- **Then** performance checks identical effects for internal projection, counts whole-task calls including N+1
  and defers unmeasured savings. MCP compares filters and response formats, flags forced chains and accepts
  optional detail. Response findings stay separate from tool ratings.

### [AC-03] Retain a command with costly output
- **Given** a High command printing unused bodies by default
- **When** verifying an output finding
- **Then** CLI checks bytes per run, scripts, a stable selector and a detail command or flag.
  Only the output gets a row rated `output`. The High command stays in the count.
  The same output rule applies to every retained command without changing removal evidence or confirmation.

### [AC-04] Prove loss of protection or excess test cost
- **Given** a patch, permissive guard, inherited environment, repeated setup or misplaced test
- **When** the tests checklist examines it
- **Then** it requires a lookup trace, wrongly accepted case, state leak, invocation counts and timings,
  or selection and ownership evidence appropriate to the claim.
  Deliberate isolation, boundary coverage and native checks survive.

### [AC-05] Check claims even when a command or link resolves
- **Given** help, a public docstring, recovery hint, link label or documented status
- **When** reviewing drift without installed tooling
- **Then** cite the conflicting current claim and executable evidence, tracing a status through producer and
  consumer. Exclude intentional aliases, history and code-only mismatches.

### [AC-06] Check dependencies before cutting or moving text
- **Given** redundant prose or a section proposed for extraction
- **When** compression or splitting runs alone
- **Then** each checks tests and contract markers for wording, headings, counts and paths before the proposal.
  Name the affected check and preserve its constraint or raise the conflict for decision.
  Missing evidence leaves a gap and no preservation claim. A match authorizes no test edit.
  Compression keeps promises, navigation, warnings and unique facts. Stronger keep signals veto splits.

### [AC-07] Keep the review portable
- **Given** the eight-area router and seven changed references
- **When** checking the delivered skill
- **Then** each file stays within 12,288 bytes and cites zero repository document IDs.
  Each selected reference works independently under the existing evidence, priority and single decision round
  of `CAP-DLV-maintenance-sweep`. The sweep applies nothing.
