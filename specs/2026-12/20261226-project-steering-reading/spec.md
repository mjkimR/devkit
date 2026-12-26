---
id: SPEC-project-steering-reading
title: Read project Steering before framing design options
summary: Give people and agents the project goals before they compare designs while keeping routine tasks lightweight.
status: in-progress
created: 2026-12-26
decomposed_from: PROP-steering-and-intent-hierarchy
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance, CAP-DLV-adaptive-development]
related_usecases: [UC-plan-and-hand-off-a-proposal, UC-drive-development-to-integration, UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-project-steering-reading] Read project Steering before framing design options

## 1. Problem Statement & Motivation

**Purpose.** People and agents choosing a design read the project's direction before comparing options. Routine fixes stay lightweight.

## 2. User Stories

- **US-1**. As a maintainer I want to write a short project goal without changing any declared local value.
- **US-2**. As a planner or developer I need even unexpected goals before I compare alternatives in
  `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration`.
- **US-3**. As a Host in `UC-advance-an-idea` I need goals before I define success and freedom to fix typos directly.

## 3. Non-Goals

**Scope Excluded**. No new lookup, seed, command, cache, role, gate, task record or background loading.
Intent selectors and links between purposes belong to `PROP-intent-applicability-and-purpose`.
This work can proceed independently.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Keep a flat project collection and scoped sources

Given a grouped project with declared values at both roots and their areas,
When a maintainer adds a headerless goal,
Then four lookup routes and two background contexts return the same selections and diagnostics.

A maintainer can add `docs/direction/steering/access.md` containing only “Keep checkout
usable with a keyboard.” No header, summary, ID or link is required. A project designer
also reads a direct project file containing a declared value. A project area, a registered
package and its area keep their own values and declarations. A planner in that package
still reads the project collection. Preserve the existing one-key-per-root constraint,
the exact source and the project grant even where a package shares the same stem.

Read `ADR-purpose-grouped-docs` §4, `ADR-grouped-docs-only` §4,
`ADR-namespace-steering-directories` §4 and `ADR-steering-documents` §4 as replaced.
Compare before and after on a grouped fixture using `devkit docs choices` by owner, area,
subject and namespace with text. Expect identical selected passages, reasons, scope,
basis and incomplete diagnostics for invalid links. The prose adds no declaration.
Compare `devkit get-context docs` at root and with `--for` in a package. The same
background summaries, caps, hints and on-demand body reads remain. Maintaining a
separate home for scoped values preserves compatibility. Topic filenames remain open.

### [AC-02] Read at the point of SDD design

Given a project whose last topic protects keyboard use,
When a planner starts or a developer frames an option,
Then the first option accounts for keyboard use and a settled repair requires zero additional bodies.

At every proposal Planning entry, the direction setter reads the full project collection
before framing options. For direct specification and a new or reopened Development
decision, read before comparing approaches. Include an otherwise unexpected goal in the
last topic and inspect the reading order against the first proposed option. Check both
direct and worker-led Planning. A routine edit on a settled design adds no such read.
The cost is one full collection for each fresh deciding context.

Under `ADR-direct-scout-discovery` §4 the caller may still give evidence questions directly
to Scouts early and verifies originals before decisions. Test that no intermediary, word
or embedding search, mandatory full metadata listing or extra brief-only designer input
appears. Metadata paging stays a last resort. Preserve the discretion to choose roles
outside discovery and the explicit orchestration exception in `ADR-decision-context` §4.

### [AC-03] Distinguish an Adaptive outcome from a specific action

Given a validated Adaptive task with two active project topics,
When a Host delegates a second experiment to a fresh designer,
Then both designers read both topics before design and a settled implementer adds zero full reads.

Read `ADR-adaptive-host-discretion` §4, `global/intent/adaptive-delegation` Priority and
Left open, `ADR-decision-context` §4 and `CAP-DLV-adaptive-development#outcome-evidence`.
Check explicit and default Adaptive intake after validating identity. Apply the owner's
decision in historical Git `8a39f39d97a94df320b0a3d1bc14d59e8ce21b4f:docs/work/proposals/PROP-project-steering-reading/envelopes/answer-01.yaml` and `ADR-project-steering-reading` §4.

- For “reduce checkout abandonment”, verify that the person or agent setting direction
  reads all active project Steering at the outset, before defining success, framing options
  or choosing the first experiment. Keep inferred criteria provisional.
- For “correct a typo”, add no full read. If the fix opens a public behavior choice,
  verify the read precedes the first design option.
- Check a Host acting alone and a transfer after the first experiment. Each fresh designer
  reads the full collection before opening or revisiting a design, including on resume.
  Apply [AC-04] to reuse and refresh. A fresh implementer following the settled design
  adds no full read.
- For both handoffs, use one governing topic and an unrelated aspiration. Verify the
  governing topic's absolute path reaches the affected delegate, who returns conflicts.
  The aspiration adds no binding constraint. Read
  `CAP-DLV-adaptive-development#governing-documents`, `ADR-adaptive-requires-document-system`
  §4 and `ADR-adaptive-kernel-recast` §4.

Verify that only this reading order binds in addition to existing limits. Keep all other
scheduling and role choices, optional discovery and briefing methods, verification duties
and explicit orchestration rules. Add no phase, approval gate or task record. Check that
the Adaptive Intent and capability cite both the retained discretion and the exception.

### [AC-04] Refresh without turning a goal into authority

Given the two-topic fixture and one prior read,
When one topic changes and the designer then loses context,
Then refresh reads one changed body and restart reads both before design.

Read `ADR-human-decision-authority` §4, `ADR-intent-records` §4 and
`CAP-DOCS-documentation-ownership#protected-changes`. After a complete read, repeat a design
decision, add, edit and remove a topic, then lose context. Compare body counts with the
fixture in the spike. Check current inventory and revisions before reuse. Refresh new
and changed bodies, discard removed text and reassess its consequences. Read all again
on context loss or uncertain freshness. No cache format is prescribed. An absent
directory is empty. Report inaccessible or incomplete inputs and keep the affected
design choice with an authorized reader while independent work continues.

Give the designer a goal that favors removing a protected feature and an Intent that
preserves it. Check that the option respects the commitment, cites its source, and
escalates only an unresolved departure. Changing a file or its location cannot erase
a human commitment. Free-form aspirations can guide reversible means inside the task.
