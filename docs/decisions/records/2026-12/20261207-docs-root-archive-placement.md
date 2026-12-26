---
id: ADR-docs-root-archive-placement
title: Archive terminal documents under each docs root
summary: For retired Living Spec documents and done or dropped milestones, we place them under <docs-root>/_archive/<kind>/ with the original remainder and judge layout on the logical path, to keep kind directories current while IDs resolve, accepting a moved roadmap archive.
proposal: SPEC-unified-docs-root-archive
supersedes: [ADR-roadmap-and-milestones-ledger, ADR-namespace-milestone-roots, ADR-viewer-namespace-roadmap-discovery]
status: accepted
created_at: 2026-12-07
---

# [ADR-docs-root-archive-placement] Archive terminal documents under each docs root

Superseded in part by `ADR-invariant-documents`: the clauses that list seven Living Spec kind directories and eight archivable directories; `invariants/` joins both lists.

Superseded in part by `ADR-purpose-grouped-docs`: the physical kind and milestone prefixes, allowed archive directory list, logical path predicate, discovery paths and completed reconcile target counterpart mapping.

## 1. Context & Problem Statement

A retired capability, use case, UX, architecture, design, domain or operations document is historical only by its status (`CAP-DOCS-document-model#terminal-statuses`). Default list and search hide it. A directory listing or a text search scoped to a kind directory still returns it. Milestones already separate history physically, but under a different convention: each roadmap root keeps its own flat `_archive/` (`ADR-roadmap-and-milestones-ledger`, `ADR-namespace-milestone-roots`). The index already resolves a document wherever it sits under `docs/`, because it walks recursively. The layout checks, entrypoint eligibility, reconcile derivation and the viewer classifiers read fixed kind-directory prefixes, so they ignore or misreport any other location.

## 2. Decision Drivers

- An agent browsing a kind directory, or searching it with `rg`, sees only current documents.
- IDs, aliases, incoming references and rule slugs of an archived document keep resolving, including citations in historical ADRs.
- Governance checks an archived document exactly as it checks the same document in place.
- One archive convention for every kind and every docs root.
- Completed spec bundles are never rewritten.

## 3. Considered Options

- **`<docs-root>/_archive/<kind-directory>/<original remainder>` for all eight kinds (selected)**: one convention. The remainder below the kind directory is unchanged, so the logical path is one segment strip. Moves the existing milestone archive.
- **A per-kind `_archive/` inside each kind directory** (`docs/capabilities/_archive/...`): extends the milestone pattern. A search scoped to the kind directory still finds the files, so the main driver fails.
- **Status only (keep the current state)**: no work. Kind directories keep accumulating retired documents.
- **Archive optional for retired Living Spec documents**: lower cost for consumer projects that already keep retired documents in place. A project that never moves anything keeps retired files in its kind directories, so the main driver holds only by convention.
- **Reconcile targets record an `id` for new entries**: weighed for spike Q3. Rejected because the preserved remainder already maps a path to its archived counterpart without ambiguity. Two files at counterpart paths would declare the same filename-derived ID, which `RULE-id-convention` already reports as a duplicate.

## 4. Decision Outcome

Chosen: one docs-root archive for every terminal document of the eight archivable kinds.

- A retired capability, use case, UX, architecture, design, domain or operations document lives at `<docs-root>/_archive/<kind-directory>/<remainder>`. `<docs-root>` is `docs/` or a registered namespace's `docs/packages/<name>/`, and `<remainder>` is the document's path below the kind directory. → `CAP-DOCS-document-model#archive-placement` (MUST).
- A done or dropped milestone lives at `<docs-root>/_archive/roadmap/MS-<slug>.md`, and a planned or active one at `<docs-root>/roadmap/MS-<slug>.md`. → `CAP-DOCS-document-model#milestone-archive-placement` and `CAP-DOCS-document-model#current-placement` (MUST).
- A done or dropped milestone's placement and duplicate-ID errors are reported whenever the file is among the run's targets (every file in a whole-workspace run), although the milestone is history. This is an exception to the explicit-targeting clause of `CAP-DOCS-document-model#historical-documents`, the same kind of exception `RULE-spec-lifecycle` has. → `CAP-GOV-spec-rules#milestone-placement-errors` (MUST).
- A done or dropped milestone's history marker covers only its own file. → `CAP-DOCS-document-model` Milestone placement section.
- An archive holds only the seven Living Spec kind directories and `roadmap/`. Any other indexed document under it is misplaced. → `CAP-DOCS-document-model#archive-directories` (MUST).
- The archive is two-way: a document lives under `_archive/` exactly when its status is terminal for its kind. No retired Living Spec document is retained in place. → `CAP-DOCS-document-model#archive-placement` and `CAP-DOCS-document-model#current-placement` (MUST).
- The logical path of a document under `<docs-root>/_archive/<directory>/`, for one of those eight directories, is its physical path with that `_archive/` segment removed. Every other path is its own logical path. Kind, area, bundle, layout and entrypoint eligibility are judged on the logical path. Reads, returned paths and viewer blobs use the physical path. → `CAP-DOCS-document-model#logical-path` (MUST); `CAP-TRACE-code-entrypoints#entrypoint-bearing-paths` (MUST).
- Readers keep discovering milestones at the legacy `<docs-root>/roadmap/_archive/`, and `RULE-id-convention` reports them as misplaced whenever the file is among the run's targets (every file in a whole-workspace run). A project that upgrades devkit before it moves its files loses no milestone from view. → `CAP-VIEW-repository-viewer` section 5 Discovery; `CAP-GOV-spec-rules#milestone-placement-errors` (MUST).
- Identity, aliases and references are unchanged: an archived document stays in the one repository-wide index, and its namespace follows its physical docs root. The history rule changes only as stated above for milestone errors and the milestone history marker.
- `RULE-id-convention` and `RULE-spec-format` scan the archive at every supported docs root. An archived document gets the same finding as its in-place counterpart. Placement that disagrees with status is a separate non-fixable error. → `CAP-GOV-spec-rules#archive-scope`, `CAP-GOV-spec-rules#placement-by-status` and `CAP-GOV-spec-rules#archive-in-scope` (MUST).
- A completed reconcile target keeps its historical path. If that path is missing, derivation binds the counterpart path across the archive boundary. No reconcile entry gains an `id`. → `CAP-TRACE-code-entrypoints#reconcile-document-side` (MUST).
- Rule-level replacement stays outside the archive. Delivering a `Replaces` rule deletes the replaced rule, so only the rules of whole archived documents keep resolving by slug.

Supersedes in part `ADR-roadmap-and-milestones-ledger`: the flat-archive clause placing done and dropped milestones in `docs/roadmap/_archive/`, and the relocation batch clause landing readers before a content-preserving move.

Supersedes in part `ADR-namespace-milestone-roots`: the clause placing a namespace's done or dropped milestones in `docs/packages/<name>/roadmap/_archive/`.

Supersedes in part `ADR-viewer-namespace-roadmap-discovery`: the clause limiting roadmap discovery to the reserved flat `_archive/` under each roadmap root.

## 5. Consequences

- Positive: a directory listing or search scoped to a kind directory returns only current documents, and every archive follows one convention.
- Positive: the index walk needs no change, and only the milestone history marker changes. Every reader with a fixed prefix moves to one shared logical-path helper.
- Negative: every reader with a fixed prefix changes together: governance rules, entrypoint eligibility, derivation, two roadmap readers, the viewer classifiers and the built viewer asset. The ten done milestones move.
- Risk: a project that upgrades devkit keeps its milestones at the legacy path until it moves them. Readers still discover them there, and `RULE-id-convention` reports each one whenever the file is among the run's targets (every file in a whole-workspace run).
- In this repository, the migration commit carries the renames, the milestone-specific rules and every file that states the milestone archive path. A revert restores today's milestone layout. The general archive rules stay in force and require no milestone to move. This decision's milestone clauses, and the milestone bullet of `ADR-archive-moves-by-author`, describe the docs-root layout. A revert that is kept therefore needs a superseding decision for both.
- Follow-up: when this decision is promoted, the earlier ADRs gain their "Superseded in part" pointers.

## 6. Confirmation

- `RULE-id-convention` and `RULE-spec-format` fixtures under both docs roots, including a malformed archived document.
- The milestone placement tests: `test_milestones.py`, `test_namespace_roadmap.py` and `milestones.test.ts`.
- A derive test in which a completed bundle's legacy target has moved to the archive.
