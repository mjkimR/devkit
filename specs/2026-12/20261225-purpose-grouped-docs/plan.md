---
id: PLAN-purpose-grouped-docs
spec: SPEC-purpose-grouped-docs
---

# Technical Plan for `SPEC-purpose-grouped-docs`

## 1. Constitution & Invariant Review

`ADR-purpose-grouped-docs` replaces the placement clauses it lists. Retain authority under
`ADR-human-decision-authority` and package eligibility under `CAP-DOCS-namespaces`.
At a5c8bae08 the accepted `PROP-invariant-documents` has no delivered kind or separate development
branch. Apply the layout-first correction to its location and archive clauses before delivery.
The Host retains its handoff and will reconcile the location through the proposal procedure before
promotion. Confirm `direction/invariants/<area>/`, adjacent `INV-<slug>/model/` and the grouped archive
in that delivery plan and review. Retain its acceptance record. The handoff added a decision and preserved evidence, leaving
859 tracked docs files and this single active spec. Refresh the map against that tip.

## 2. Architecture Overview & Impact

The original delivery used four ordered steps with a sequential checklist. The root selector, installed bundle, live move
and governance checks share paths and generated outputs. Serialize these changes and exercise
independent components in parallel inside each step. No new dependency edge.

- US-1, AC-01. Extend `packages/devkit-docs/src/devkit_docs/base/layout.py#is_proposal_anchor`
  and its peers for the grouped depth. Extend documents `models/kinds.py#definition` and
  `models/archive.py#logical_path` with one group map. Keep physical paths for I/O and output.
  Separate layout evidence from identity so unknown files cannot be silently claimed.
- US-2, AC-02, AC-03, AC-06. Use grouped roots in live work. Resolve historical aliases only for historical evidence. Distribution checks actual
  seed destinations before writes without importing docs. Use the shared layout in document and
  development consumers and retain physical work anchors in `DESIGN-proposal-handoff`.
  Check graph refresh with `DESIGN-document-graph-refresh`. Repair glossary links in
  `DOMAIN-feedback-lifecycle` and `DOMAIN-override-lifecycle` without changing lifecycle events.
  Verify search routes in `OPS-search-mode-and-model-routing` since only glossary paths move.
  Update architecture, Viewer classifiers, handbook inputs, delivery assets and affected selectors
  listed in the blueprint. Keep the same screens, source revisions and existing release snapshots.
- US-3, AC-04, AC-05. Use documents `repositories/index.py#is_document_path` for eligibility,
  `models/parse.py#body_references` for citations, `models/supersession.py#supersedes_ids`
  for predecessors and `utils/paging.py#page` and `utils/paging.py#check_page` for paging.
  Separate adoption parsing since a citation grants no applicability.

Use `repositories/index.py#DocumentIndex.is_historical_path` and
`packages/devkit-dist/src/devkit_dist/base/docs_layout.py#grouped_path` to resolve immutable independent
evidence links. Extend the Markdown check with a bundle-provided relocation so document model knowledge
stays in the docs bundle. Keep the same check for missing destinations and live links.

## 3. Component & Interface Design

```text
current files -> documents use case -> scoped passages -> CLI
devkit docs choices [--owner ID | --subject KEY | --area AREA]
  [--namespace NAME | --all-namespaces] [--text] [--format json] [--limit N] [--offset N]
```

`CAP-DOCS-document-lookup` owns the subject, source and applicable scopes, canonical owner, path,
inclusive lines, basis, status, source link and optional text. Sort by subject, scopes, owner and
passage before paging. Use explicit namespace selection without a seed. The command reference owns
flags and diagnostics. Use the existing advisory boundary.

## 4. Storage & State Management

Follow the placement table and declaration syntax of `PROP-purpose-grouped-docs-target`.
Keep one physical source. Snapshot the tracked endpoints before moving and compare identities.
Installed project owners switch paths manually. Block affected writes during an incomplete move. Refresh the selected skeleton
and receipt with sync. Keep past decisions and work evidence tied to their original source.

## 5. Error Handling & Edge Cases

Check previous decision months separately from grouped records. Exclude package subtrees, remarks and empty directories.
Report competing homes and stop writes. Treat partial ownership as a warning under AC-05.
Keep a human review for absent links, authority and the filing exercise.

## 6. Verification & Test Plan

Pin current IDs and physical paths, exercise grouped readers and old-file refusal on fixtures, then verify
the switched tree, links, sync and recovery. Compare query outputs to the independent trial key.
Run `just lint-check`, `just check`, `just test-affected`, affected E2E, Viewer frontend checks,
`uv run devkit sync --check` and `uv run devkit rules check`. Rerun affected checks after repairs.

## Implementation evidence

The source snapshot was a5c8bae08 after promotion. A rehearsal on a separate copy and the live
inventory each preserved 476 indexed owners with their aliases, statuses, areas and namespaces.
The 859 tracked files under docs map one to one. The root guide stays in place. In the original test a conflicting old
file refused selection. On the returned contract it blocks writes alone. Grouped readers ignore it.
The delivery examples route a project value to direction, a glossary term to background, the
transferred rule to the invariant, the interface to its capability, the adopted rationale to records
and the open proposal to work. Score independent first choices separately from passage retrieval.

One implementation choice preserves immutable evidence links. The rule evaluator exposes a
relocation supplied by the docs rule. Missing and conflicting targets remain errors. The Viewer
resolves the same suffix from the selected source without creating an identity index on Files open.
A raw Markdown client on a newer branch can still encounter old paths in historical spec bundles.
The original revision retains their literal targets.

The approval and status of `PROP-invariant-documents` are unchanged. This change reserves the path.
The Host retained responsibility for the pending proposal's pre-promotion location correction.

## Returned implementation plan

Decision 02 changes the live installation contract. The Host ordered a fresh high review against
AC-02, AC-03 and AC-06. The accepted range through worker-07 remains evidence for unchanged
relocations and passage selection. Recheck the manual switch on this tip. Keep the original
inventory as historical evidence. The Host retains the invariant proposal correction.

- Replace layout selection in `packages/devkit-dist/src/devkit_dist/base/docs_layout.py#check_docs_root`
  with a grouped destination and a bounded precondition on previous prefixes. Keep
  `#grouped_path` and `#previous_path` for historical equivalence. Grouped paths need no election.
- Use `packages/devkit-docs/src/devkit_docs/base/layout.py#PROPOSALS` for live anchors.
  Remove dual discovery and graph scans for unrelated files. Keep explicitly historical lookup.
  Align Development consumers and project fixtures with this grammar, then check distribution,
  workflow, Viewer and release readers. No migration program or new feature edge.
- Supersede the installed layout clause through a narrow decision. Update the affected
  contracts, remove the switch procedure and retain one short manual remedy.

## Implementation choices from review

- Use `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py#Workspace._proposal_root`
  to check the complete unit path. A workflow can split the proposal prefix between its work
  directory and template. Keep this check separate from historical projection. Reuse
  `check_docs_root` for each dependent write, including unregistered packages a fixer can touch.
- Extend `grouped_path` to map earlier milestone archives for pinned snapshots. Both graph capture
  and indexing use the result for classification and retain the physical path for evidence.
- The context-link helper uses a shell check for files left after a manual move. It runs in
  consumer worktrees without Python. Empty directories do not compete with a grouped source.
