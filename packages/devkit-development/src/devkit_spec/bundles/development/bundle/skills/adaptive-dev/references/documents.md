# Project documents

1. Use the project's document system:
   - Keep the project's existing document destinations and formats; read `uv run devkit get-context docs` and the relevant writing instruction before authoring, and locate documents with `uv run devkit docs search|list|resolve|refs`.
   - The docs bundle's instructions own the document rules; this reference adds only what adaptive development changes.
   - If the project opted the docs bundle out, follow its own document conventions instead: the docs instructions this reference names then have no target.
2. If the project has no document yet, record that in current context and seed no document tree; write the first document only when a retained subject warrants one, in the document system's kind and destination.

## Governing documents

1. Before splitting work, find the documents that govern the goal: structure or architecture, glossary or steering, capability, invariant or use-case contracts and decisions.
2. Name them to each agent whose work they constrain, by ID or by absolute path where a document has no ID. An agent returns a conflict with one instead of resolving it silently.
3. Record an interface that outlives the work as a planned rule (`[planned]`) of a capability or invariant document or in a `status: planned` document when later readers need it.

## Document step

1. Before you land work that changed retained behavior, structure or choices, take the document targets and uncovered paths from `uv run devkit adaptive plan --tier batch --base <batch base>`: each target is a current document whose `entrypoints` cover a changed path; each uncovered path is a changed path no document and no `docs.ignore` prefix covers.
2. Update them yourself or give them to a `documenter`.
3. Update the current-state documents the subject warrants: retained behavior in a capability, an invariant document or a use case, structure and boundaries in architecture, and lasting technical rationale under `decision-writing`. A documenter returns `undocumented` for a path that warrants a document still missing.
   Keep each explicit answer for later cases in Intent by `intent-writing` even without an ADR or retained experiment.
   With the docs bundle opted out, keep it in the project's durable equivalent. Link the original from current context.
4. Describe the current state, not iteration history; write nothing for a discarded experiment.
   - To record agreed direction before the code that delivers it is retained, write a `status: planned` document or a planned rule of a capability or invariant document; no SDD proposal or spec is needed.
   - When the work delivers planned direction, remove the rule's `[planned]` marker or set the document `active` with it. When the direction is dropped, remove the planned rule, or delete or retire the planned document; retire by the retirement procedure of `living-spec-writing` (`status: retired`, moved to its docs root's `_archive/`).
5. Compare a returned document with the implementation at its described source identity; a planned rule of a capability or invariant document, or a `status: planned` document, is not a defect, and an unmarked statement of unimplemented behavior in an `active` document is one. Find it in this comparison: no check detects it.
6. Run `uv run devkit rules check` on changed documents, plus any document checks the project defines; report a check that could not run as unverified.
7. In `.devkit/adaptive-dev.md`, map each retained behavior, structure or choice to its document ID, or its path where it has no ID, or mark it `undocumented`. Link the document, never copy its content; keep `undocumented` entries, since they show a later SDD adoption which retained items lack a document.
8. Add no per-change record, SDD Unit, approval or envelope for document work.

Example map: `shared list editing: CAP-<AREA>-<slug>`, `storage boundary: docs/system/architecture/storage.md`, `last-write-wins merge: undocumented`.

## Formal responsibility and maintenance

Assess design, domain and operations against the retained source identity: affected IDs or canonical destination,
changed statements, one owner, maintenance action and verification; record a bounded reason when unaffected. Route
each fact by the fact-type table of `living-spec-writing` and write by `design-writing`, `domain-writing` or
`operations-writing`.

Follow `living-spec-writing` for support regeneration and shared support users, rename, area and root moves, split,
reclassification, folding, and retirement with its archive move and source provenance. Reclassify or retire without
ADR fields: supersession belongs to ADRs under `decision-writing`, so name the successor of a design, domain or
operations document in prose or a `related_*` field, never in `supersedes` or `superseded_by`. Run
`uv run devkit rules check` after composed operations and fix what it reports, such as obsolete DESIGN entrypoints
a source deletion leaves; then review ordinary link destinations and source agreement yourself: no check proves them.

Return source-specific results and gaps to the Host's context map, using IDs or `undocumented`. If source changes,
invalidate its affected evidence and recompare. These procedures create no implicit Unit, envelope, gate or approach
change and preserve existing SDD history bytes.
