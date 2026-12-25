---
id: SPEC-purpose-grouped-docs
title: Group documents by purpose and find decisions by subject
summary: Group project and package documents by purpose, keeping kind and area within each group. Find the decisions that apply to a subject across those groups without duplicating rules.
status: planned
created: 2026-12-25
supersedes: PROP-decision-document-layout
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-purpose-grouped-docs] Group documents by purpose and find decisions by subject

## 1. Problem Statement & Motivation

Handed off from proposal PROP-purpose-grouped-docs on 2026-12-25.
- **Preserved Materials**: `docs/materials/2026-12/20261225-purpose-grouped-docs`
- Target Docs Blueprint: `PROP-purpose-grouped-docs-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A contributor deciding who may handle a small fix needs the applicable commitments. A contributor
filing the rationale for that choice needs to know where to write. The first question crosses kinds.
The second starts with the purpose of the document.

**Hypothesis.** Grouping by purpose reduces wrong first choices when browsing or filing a document.
One scoped lookup can still return the same applicable passages after a feature moves to another area.
Test these claims separately. A shorter list of root directories adds a step to many paths.

The user chose a variant of D in `MAT-decision-tree-options` for fresh Planning. Place invariant
documents in `direction/invariants/`, changing the example in that study. Retain the on-demand
lookup from B. Exclude migration cost only when ranking layouts. Budget and verify the migration
for installed projects as well as this repository. `MAT-purpose-layout-predecessor` links the earlier
proposal, review evidence and decision. Its approval covers B alone.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Group documents by purpose and find decisions by subject so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

1. Give fresh readers the same tasks under B and the selected D. Where do they file a project
   value, a glossary term, a rule, an interface promise, a rationale and an open proposal?
   Count wrong destinations, backtracks and directories opened. Which group boundaries need examples?
2. Can an agent distinguish a declared adoption from an incidental mention? Replay
   `MAT-decision-layout-trials` for Adaptive development, explicit orchestration and a package
   addition. Compare exact passages, applicability and words read with an independently prepared
   answer. The trial measured A and B. It gives no observed result for D.
3. Which paths identify a document, a write boundary or a workflow Unit? Inventory literals,
   depth tests, templates and generated paths. How will old clients, pinned Git trees and a package
   still using the previous layout behave during an upgrade?
4. Can a fresh checkout locate and resume work throughout the move, including the migration's own
   records? Rehearse interrupted sync, a conflicting destination and a branch created before the move.
   Establish which operations can continue and which require reconciliation before writing.

### 3. Proposed Design & Impact

#### Planning decisions

The user selected the grouped tree with invariant documents under direction.
`ADR-purpose-grouped-docs` records the placement clauses to replace.
`PROP-purpose-grouped-docs-target` holds the rule drafts, path map, upgrade cases and
reader checks. The lookup tests whether the layout remains usable across groups.

I compared a minimal change, B and the selected D on recurring costs. The minimal change
retains two uses for Steering. B preserves short paths. D keeps a stable set of purposes
when kinds grow and retains area boundaries. The choice accepts the extra directory depth.
The user excluded migration costs from this ranking. They matter to delivery because a
published reader can write a second owner. Use high effort for the upgrade.

`MAT-purpose-grouped-trials` reports two misses per reader and ten versus fourteen
directory descents. The filing hypothesis remains unproved. Include the transferred rule
and its capability interface side by side in the entry guide. The scoped fixture matched
all 36 cases. Verify the actual query against the fixture during Development.

Keep one source per statement. A directory confers no permission. For the same small fix
Adaptive leaves delegation to the Host, while explicit orchestration delegates a diagnosis,
edit and test unit on a capable host. Preserve the existing exceptions. An implication
needs its premises and reasoning. No authority tags are required.

Prefer layout first and serialize shared path changes. Preserve the accepted invariant
decision history. Reconcile its location with the delivery owner before either ordering
produces incompatible writes. Leave optional remarks at their existing non-document path.
Limit changes to project configuration to moved path patterns and to the installation
receipt to sync output.

#### Where each document belongs

```text
docs/
  README.md
  direction/{steering,intents,invariants}/
  behavior/{capabilities,usecases,ux}/
  system/{architecture,designs,domain}/
  reference/{background,development,operations}/
  decisions/{records,materials}/
  work/{roadmap,proposals}/
  _archive/<group>/<kind>/...
  packages/<name>/...
```

Keep area directories inside area-specific kinds and date directories inside dated kinds.
Keep shared Steering values at the kind root and area-specific ones in their area. Move descriptive
background, including the glossary, synonyms and UX register, from `steering/` to
`reference/background/`. Keep design bundles, diagrams and parent-owned artifacts with their owners.
Keep a proposal's evidence in its bundle until handoff. Keep independent research under
`decisions/materials/`. Account for optional stores such as `CAP-DOCS-volatile-remarks` explicitly
when inventorying a consuming project.

Mirror eligible kinds and the archive under each registered package root. For example, a done package
milestone moves to `docs/packages/mobile/_archive/work/roadmap/`. Keep project proposal bundles under
`docs/work/proposals/` with their namespace metadata (`CAP-DOCS-namespaces`, lines 58–69).
Leave dated workspaces and history under `specs/`. Keep every ID, alias, scope and status across a move.
Repair live relative links and fragments in both directions. Preserve historical evidence at its source revision.

#### One owner per statement

Apply `ADR-human-decision-authority` and `CAP-DOCS-documentation-ownership` at the passage.
A human choice, a delegated means and a consequence derived from stated premises can share one rule
in one invariant document. Keep all behavior rules of a transferred subject together. A directory
grants no authority. A package may narrow a delegated choice only within the project grant.

`PROP-invariant-documents` remains accepted. Its lines 73–84 place invariant documents beside
capabilities. Reconcile that placement explicitly in the Planning blueprint and proposed decision,
including the affected path contracts, templates and checks. Reserve
`direction/invariants/<area>/` in each eligible root. If the kind has shipped, relocate each document
with its model and verify the evidence links. If it has not, carry the placement correction to its
delivery owner before implementation. Neither handoff depends on the other. Read each behavior rule
from its capability until its subject transfers, then from its invariant document. Keep interface
commitments with the capability.

#### Find a subject across groups

Offer one read-only query over current owners and declared links. From a feature follow its own
choices and adopted subjects. From a subject show its consumers separately. A reverse citation
cannot import a consumer's other choices. Resolve aliases before deduplication and keep distinct
applicability. Return structured results the Viewer can reuse with subject, source and applicable
scopes, owner ID or scoped file, passage range, governing basis and source link. Return exact text
on demand. Report ambiguous targets, missing evidence and local conflicts at their sources.
A broken link is detectable. An omitted adoption needs independent review.

#### Bootstrap and migration

Plan four dependent waves. Each needs a verified result before the next can use it. The same
path must identify one owner for lookup, editing, review and recovery. Moving files independently
of their readers risks losing the very work records needed to repair a failed migration.

1. **Map the baseline.** Pin the source tree. Inventory every root, live work branch, archived
   document, support file, incoming link, alias and boundary. Map destinations and compare resolved
   targets. Include logical archive paths and exact anchor depths
   (`packages/devkit-docs/src/devkit_docs/features/documents/models/archive.py:40-73` and
   `packages/devkit-docs/src/devkit_docs/base/layout.py:49-83`).
2. **Prepare readers before moving files.** Exercise both layouts on copies. Cover discovery,
   context, search, references, evidence, checks and fixes, scaffolding, seeds, sync and register
   writes. Verify per-root selection before seeding to prevent duplicate glossaries
   (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:6` and
   `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py:40,232`).
   Test a fresh install, an unmigrated project and packages at different stages. Refuse ambiguous
   writes and report both paths. Preserve project content pending explicit migration.
3. **Switch live paths together.** Recheck the baseline before moving. Update authoring guidance,
   public examples, tests, affected-test selection and workflow readers. Rehearse backlog pickup,
   Planning, handoff, feedback transfer, resume and milestone reopening against the same candidate.
   Check Unit discovery (`packages/devkit-development/src/devkit_spec/base/units.py:13-40`),
   Viewer roadmap discovery
   (`extensions/devkit-viewer/src/devkit_viewer/features/browse/repositories/worktree.py:213-227`)
   and release handbook inputs (`scripts/handbook.py:45-46,229-233`). Read older glossary and support
   paths at pinned revisions. Preserve released handbooks and completed snapshots.
4. **Verify recovery and selection.** From a clean checkout compare discovery, graph, ownership,
   search expansion, context and release output against the baseline. Run the lookup trials after
   adding a consumer, splitting a subject and moving an area. Interrupt the move and prove rollback
   before recommending the upgrade.

Limit changes outside the document and delivery packages to affected consumers, guidance, paths
and tests. Treat the installed layout as an external contract.

### 4. Lifecycle & Retirement Criteria

Require one destination per source, no lost work or broken live links, every expected passage once
per applicable scope and no unrelated package choices. Inject a missing adoption and compare the
reverse view with the expected consumers. Revisit grouping if readers repeatedly misfile documents.

On collision, stale input or unresolved ownership, preserve both sources and stop the affected move.
After a failed switch restore the matched readers, files, links and work records from the pinned
baseline. Verify the same work can resume and a retry creates no second owner.

**Scope excluded.** No invariant kind implementation, rule transfer, change to authority or
delegation policy, mandatory index, new Viewer screen or rewrite of historical snapshots.
`PROP-feature-intent` owns Intent semantics. `PROP-decision-context` owns assignment-specific
delivery. `PROP-orchestration-intent` owns the paired feature records.

