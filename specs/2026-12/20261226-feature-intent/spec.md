---
id: SPEC-feature-intent
title: Record Intent for recurring feature trade-offs
summary: Let a person settle a recurring trade-off once. Agents record it from decisions already made, act on it without asking again and ask only when a choice is uncovered, in conflict or would change it.
status: in-progress
created: 2026-12-26
depends_on:
  - SPEC-human-decision-authority
  - SPEC-purpose-grouped-docs
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-documentation-ownership
  - CAP-DOCS-docs-bundle
related_usecases:
  - UC-find-the-right-documents
workflow: sdd-spec-feature
---

# [SPEC-feature-intent] Record Intent for recurring feature trade-offs

## 1. Problem Statement & Motivation

A person decides that `/orchestrate` hands off even a small fix and accepts the extra time and tokens. Weeks later an
agent wonders whether a preference for speed changes that, or edits the shared text so that it does. The person then
answers the same question again, or loses the choice without noticing.

- The decision exists, but not where the choice comes up. `uv run devkit docs choices --subject delegation --text`
  returns three capability rules. None states the accepted cost, which stands only in the consequences of
  `ADR-active-orchestrate-delegation`.
- `SPEC-human-decision-authority` settled who may change a commitment. No rule says that an agent proceeds on a settled
  trade-off without asking, or that an answer is kept so that the question does not return.
- `CAP-DOCS-document-model#direction-placement` reserves `direction/intents/<area>/`, and `devkit docs choices` already
  reads records there. No instruction or template says what to write.

This change serves the goal of `MS-human-decisions`: agents resolve recurring choices without asking again. The
proposal of this work agreed the direction, `ADR-intent-records` holds the decision, `target-docs.md` the drafts and
`MAT-feature-intent-check` the evidence of the format check.

## 2. User Stories

- **US-1**: As the person responsible for a trade-off, I want to settle it once, so that agents ask me only about what
  is new.
- **US-2**: As an agent that meets a settled trade-off, I want its priority and accepted cost where the choice comes up,
  so that I proceed without a question and leave the decision intact.
- **US-3**: As an agent that receives an answer for later cases, I want to know where to keep it, so that the question
  does not return.

## 3. Non-Goals

1. **Scope Excluded**: a required Intent for each capability, package or task.
2. **Scope Excluded**: a document ID scheme or indexed kind for Intent, or a new directory layout.
3. **Scope Excluded**: adoption in devkit features, and changes to delegation policy, workflow steps or context delivery.
   - **When to Reconsider**: a feature owner adopts the first record.
4. **Scope Excluded**: a new check of the record body. `FB-direction-records-references-unchecked` tracks the gap.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The docs bundle ships the instruction and template
- **Given** a project that selects `docs:core`
- **When** `devkit sync` runs
- **Then** `.devkit/managed/docs/instructions/intent-writing.md` and `.devkit/managed/docs/templates/intent.md` exist,
  and `devkit get-context docs` lists `intent-writing` with a description of at most 300 characters that starts with
  `Read before` and names both acting on a record and asking a person to settle a trade-off

### [AC-02] The lookup reads a record made from the template
- **Given** a record at `docs/direction/intents/<area>/<key>.md`, filled from the template for a subject that nothing
  else declares
- **When** `devkit docs choices` runs with `--subject <key>`, and with `--owner` for a capability that declares
  `Applies: global/intent/<key>`
- **Then** both runs exit 0, list the four declared sections `situation`, `priority`, `left-open` and `ask-first` and
  report no notice

### [AC-03] An agent acts on a settled trade-off without asking again
- **Given** a record whose cited decision is in force
- **When** an agent follows `intent-writing` for a case within the situation, also one that no example names
- **Then** the instruction directs it to look for the record before asking, to apply the priority and to ask only when
  the change would alter the commitment, governing decisions conflict, or the record leaves a choice unsettled that
  exceeds the agent's discretion
- **And** a record that differs from its decision is corrected to the decision, and a missing source changes neither the
  current rules nor the commitment

### [AC-04] A record holds only what a person settled
- **Given** decisions of the responsible person and an agent's own inferences
- **When** an agent writes a record by `intent-writing`
- **Then** the instruction admits only sourced priorities, costs and freedoms, keeps out inferences and choices that only
  a gate policy accepted, and requires no confirmation of a fully sourced record, whose priority the agent quotes in its
  report

### [AC-05] An answer for later cases is kept
- **Given** a question about a trade-off that can come back
- **When** the person answers it for later cases
- **Then** the instruction directs the agent to name the covered cases in each option and to record the answer before the
  task ends, also when it leads to no other change
- **And** an answer without any scope covers the present task only

### [AC-06] Each statement keeps one owner
- **Given** the fact-type table of `CAP-DOCS-documentation-ownership#fact-type-routing` and its copy in
  `living-spec-writing`
- **When** the change is complete
- **Then** both tables hold the same 16 rows, one of them for the Intent record, and `living-spec-writing` points to
  `intent-writing` without repeating its rules
- **And** the three capabilities state the ten rules drafted in `target-docs.md`, `ADR-intent-records` cites them by rule
  ID, and the glossary and the `devkit docs` reference name the record

### [AC-07] Fresh readers can follow the final text
- **Given** one or two readers without earlier context and the final instruction and template
- **When** they find and act on a record, handle a change to both delegation choices and receive an answer for later cases
- **Then** they ask no needless question, keep the Adaptive and the explicit `/orchestrate` choice intact and record the
  lasting answer
- **And** `plan.md` states the result with its limits; a failure leads to a corrected wording

## 5. Assumptions

- An answer for later cases is a Living Spec change, so it raises an SDD `session` task to `spec` under the present
  workflow. This change leaves that as it is.
- The order with the proposal for invariant documents is free: both edits of the fact-type table apply in either order.

## 6. Source feedback

- None received. `FB-direction-records-references-unchecked` was observed during Planning and stays open.
