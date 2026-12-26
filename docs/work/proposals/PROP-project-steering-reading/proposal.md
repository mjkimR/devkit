---
id: PROP-project-steering-reading
title: Read project Steering before framing design options
summary: Give people and agents the project goals before they compare designs while keeping routine tasks lightweight.
status: reviewing
created_at: 2026-12-26
size: M
target_area: behavior/capabilities/harness/
boundaries:
  owns:
    - docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    - docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    - docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/behavior/usecases/delivery/
    - docs/direction/intents/delivery/adaptive-delegation.md
    - docs/decisions/records/
    - docs/system/architecture/ARCH-04-delivery-strategy.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-docs/tests/integration/features/documents/
    - packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py
  excludes:
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-dist/
    - docs/reference/background/
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
task_kind: feature
decomposed_from: PROP-steering-and-intent-hierarchy
workflow: sdd-proposal
---

# [PROP-project-steering-reading] Read project Steering before framing design options

**Purpose.** People and agents choosing a design read the project's direction before comparing options. Routine fixes stay lightweight.

## Request

### Read project Steering before shaping a design

Keep a single, flat `docs/direction/steering/` directory at the project root. Let maintainers write short,
free-form Markdown about the product's purpose, long-term goals, design philosophy, principles and non-goals.
Keep glossaries, style references and other background in `reference/background/` for reading on demand.
Keep recurring trade-offs, accepted costs and open choices in Intent. A goal can point to those records.
Reading a goal grants no authority to change a commitment or expand the task.

Have the agent responsible for direction read every Steering document in full before framing options.

- In SDD, read at the start of proposal Planning. For direct specification or a design question that arises
  during Development, read before choosing or revisiting a direction.
- In Adaptive, read at the outset when the user delegates an outcome, before defining success or choosing
  a first experiment. For a specific action, read when it first requires design judgment. A routine fix can
  proceed directly. If the fix reveals a choice about public behavior, read before comparing alternatives.
- Reuse the reading in the same context. Refresh changed sources and read again after context loss.
  Keep work on a settled design lightweight. Avoid a new Adaptive phase, approval gate or blanket loading
  for every worker. Measure the added reading on a delegated goal and a routine fix before proposing a cap.

## Rationale

A planner may miss a project's direction by deciding which summaries matter before framing the options.
Loading every reference for every role also costs context. Separate concise project direction from detailed
reference material and read it at the point where it can affect the design.

Reconcile `ADR-steering-documents`, `ADR-purpose-grouped-docs` and `ADR-intent-records` with the authority
limits in `ADR-human-decision-authority`. Check existing paths and callers against `CAP-DOCS-document-model`
and `CAP-DOCS-document-lookup#choice-selection`. Account for existing project, package and area Steering
and preserve the sources of settled choices when changing their representation.

## Non-Goals

Intent selectors and links between purposes belong to `PROP-intent-applicability-and-purpose`.
This work can proceed independently.

## Evidence

The user chose to split ~~PROP-steering-and-intent-hierarchy~~ at `b03b4ae3e229fcb0b4e6ab47d5f2bde8f607d169`.
Read the original request in `docs/work/proposals/PROP-steering-and-intent-hierarchy/materials/pickup.yaml` and the Scout findings in
`envelopes/scout-01.yaml` under that proposal at the same revision.
The local copies in `materials/` preserve the comparisons and an unreviewed design candidate.
Recheck the evidence during Planning. The split settled no design choice.

## Planning decisions

Use the existing flat project path for the full read. A maintainer can write a short goal
without a header or choice declaration. Keep local values at their current homes. This
separates what everyone designing for the project reads from what applies to one choice.
No file moves, new seed, index, command or argument are necessary.

The person or agent who frames options reads the topics. A Host handing off an outcome
without framing it gives the deciding agent access within its assignment. Before splitting
Adaptive work, identify the governing documents. Name each by ID or, for ID-free topics,
absolute path to each agent whose work it constrains. Return any conflict to the Host.
A directory alone is insufficient. A Host that defines
success has already taken that responsibility. An implementer following an agreed design
needs the applicable constraints in the existing brief. A second agent who reopens the
design needs the full collection. If access is restricted, keep the choice with an
authorized reader and share only permitted guidance. Keep early evidence gathering
independent of this choice.

We considered using only the summary list. It omits free-form goals. Reading every package
and area with the project would impose unrelated costs and could misstate a local priority.
Adding a second register would require authors to maintain the same inventory twice.
The alternative designer's brief and the source probe support reuse within a context and
a fresh check on additions, edits and removals. The sample added 82 bytes for one delegated
goal and zero for a routine fix. It gives no basis for a cap.

The owner chose the required read for all future Adaptive tasks
(`envelopes/answer-01.yaml`, `adaptive-reading`). Advice alone lets the designer set
success before seeing a project goal. The owner accepts the full read in each fresh
deciding context and refreshes on change. This is the sole exception to the ordering
freedom and certain-loss test in `ADR-adaptive-host-discretion` §4. Other decision lookup
and briefing methods remain optional under `ADR-decision-context` §4.

## Acceptance Criteria

### [AC-01] Keep a flat project collection and scoped sources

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

Read `ADR-adaptive-host-discretion` §4, `global/intent/adaptive-delegation` Priority and
Left open, `ADR-decision-context` §4 and `CAP-DLV-adaptive-development#outcome-evidence`.
Check explicit and default Adaptive intake after validating identity. Apply the owner's
decision in `envelopes/answer-01.yaml` and `PADR-project-steering-reading` §4.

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

## Lifecycle and verification

Retire the change with the shipped source guidance, matching Living Spec, checks of the
four scenarios and a documented fixture replay. Review actual ordering on representative
walkthroughs alongside guidance tests. Static text alone cannot establish what a model
read. Keep unknowns visible. Reconsider the loading cost only with larger project data.
Leave the installed background provider, scoped lookup and historical evidence intact.
