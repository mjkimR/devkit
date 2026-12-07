---
id: PROP-unified-docs-root-archive-target
title: Living Spec targets for docs-root archives
proposal: PROP-unified-docs-root-archive
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/decisions/2026-11/20261102-roadmap-and-milestones-ledger.md
  - file: docs/decisions/2026-11/20261104-namespace-milestone-roots.md
  - file: docs/decisions/2026-11/20261104-viewer-namespace-roadmap-discovery.md
  - file: docs/roadmap/README.md
  - file: docs/development/reference/viewer.md
  - file: docs/roadmap/_archive/MS-adaptive-development-runtime.md
  - file: docs/roadmap/_archive/MS-backlog-subagent-roles.md
  - file: docs/roadmap/_archive/MS-capability-contract-status.md
  - file: docs/roadmap/_archive/MS-documentation-system-evolution.md
  - file: docs/roadmap/_archive/MS-git-operator-lifecycle-refinement.md
  - file: docs/roadmap/_archive/MS-idea-incubation.md
  - file: docs/roadmap/_archive/MS-maintenance-operations.md
  - file: docs/roadmap/_archive/MS-maintenance-run-history.md
  - file: docs/roadmap/_archive/MS-monorepo-namespace-support.md
  - file: docs/roadmap/_archive/MS-ux-documentation.md
---

# Living Spec targets for `PROP-unified-docs-root-archive`

`PADR-docs-root-archive-placement` decides the layout and `PADR-archive-moves-by-author` decides who moves a document. The user decided that placement holds in both directions, as it does for milestones: no retired Living Spec document is retained in place.

Terms used below:

- The *docs root* is `docs/` or a registered namespace's `docs/packages/<name>/`.
- The *archive* is `<docs-root>/_archive/`.
- The *logical path* is the physical path with the one `_archive/` segment directly inside its docs root removed.

## CAP-DOCS-document-model

Add these rules to section 3.1 after **Living Spec status**:

1. **Archive placement**: WHILE a capability, use case, UX, architecture, design, domain or operations document has `status: retired`, compared as in `CAP-DOCS-document-model#living-spec-status`, the document MUST live at `<docs-root>/_archive/<kind-directory>/<remainder>`, where `<remainder>` is its path below the kind directory. `RULE-id-convention`
2. **Current placement**: WHILE a capability, use case, UX, architecture, design, domain or operations document or a milestone has `status: planned` or `active`, the document MUST NOT live under an archive. `RULE-id-convention`
3. **Logical path**: Every judgment of kind directory, area, bundle, layout grammar and entrypoint eligibility MUST use the document's logical path, and every read, returned path and reported location MUST use its physical path.
4. **Archive moves**: WHEN a change sets or clears a terminal status of a capability, use case, UX, architecture, design, domain or operations document, the same change MUST move it across the archive boundary with its whole design bundle or `<ROLE-ID>/artifacts/` subtree, keeping filename, ID and aliases.
5. **Archive link repair**: WHEN a change moves a document or bundle across the archive boundary, the same change MUST repair every relative Markdown link that crosses the moved boundary, in both directions. `RULE-markdown-link`
6. **Archive move collision**: IF the destination of an archive move already exists, THEN the move MUST stop without overwriting or partially moving any file.

Leave `CAP-DOCS-document-model#terminal-statuses`, `#historical-documents`, `#identity` and `#location` unchanged. The index already walks the archive, and an archived document keeps its identity, aliases, references and status-derived history. Add one sentence to the section 3.3 retirement prose: retirement moves the document into its root's archive (rule **Archive placement**). Replace the sentence "Same-kind rename/root move carries the bundle or artifact subtree and repairs ordinary links" with a citation of **Archive moves** and **Archive link repair** for archive moves.

Replace the **Milestone placement** section text: planned and active milestones use `<docs-root>/roadmap/MS-<slug>.md`, and done and dropped milestones use `<docs-root>/_archive/roadmap/MS-<slug>.md`, with the same filename, ID and aliases (`PADR-docs-root-archive-placement`, `ADR-namespace-milestone-roots`). Other nesting stays invalid, and so does a roadmap directory under an unregistered `docs/packages/<name>/`. The check line stays `RULE-id-convention`, `test_milestones.py`.

In the section 3.2 kind table, change the `MS` row to `<docs-root>/roadmap/MS-<slug>.md` (planned/active) or `<docs-root>/_archive/roadmap/MS-<slug>.md` (done/dropped). Below the table, add one sentence: a retired Living Spec document of any of the seven kinds keeps its row's layout below `<docs-root>/_archive/`.

## CAP-GOV-spec-rules

Add rules to section 3.4 `RULE-id-convention`:

1. **Archive scope**: `RULE-id-convention` MUST check the files under `<docs-root>/_archive/<kind-directory>/` and `<docs-root>/_archive/roadmap/` of every supported docs root against the layout of their logical path. Each such file MUST get the findings and fixes the rule gives the same file in place.
2. **Placement by status**: IF a document's location disagrees with the **Archive placement** or **Current placement** rule drafted above for `CAP-DOCS-document-model`, THEN `RULE-id-convention` MUST report a non-fixable error naming the expected physical path. The error is reported in addition to the file's other findings.

Add a rule to section 3.5 `RULE-spec-format`:

5. **Archive in scope**: `RULE-spec-format` MUST check the Markdown files under `<docs-root>/_archive/<kind-directory>/` and `<docs-root>/_archive/roadmap/` of every supported docs root. It applies the scope exclusions and checks of their logical directory.

Extend the section 3.5 **Scope** bullet with these archive directories. Rewrite the placement sentence of the **Milestone validation contract**. Within a docs root, `roadmap/MS-<slug>.md` holds planned and active milestones and `_archive/roadmap/MS-<slug>.md` holds done and dropped ones. The namespace mapping uses the logical path. "Placement checks never move files" stays. Update the `RULE-id-convention` catalog row in section 3.1 to name archive placement. The Scope Excluded line "no fix ever moves or renames a file" stays unchanged.

A **Legacy status fix** that rewrites `deprecated` to `retired` leaves the document in place. The new **Placement by status** error then reports the move, and the author performs it by **Archive moves**. Document this sequence in the `RULE-spec-format` guide.

## CAP-TRACE-code-entrypoints

Section 3.1:

5. **Entrypoint-bearing paths**: Replaces **Entrypoint-bearing documents**. The entrypoint-bearing documents MUST be the Markdown files whose logical path (`CAP-DOCS-document-model`, **Logical path**) lies under `docs/capabilities/` or `docs/usecases/` of a docs root, or is a design bundle anchor `designs/<area>/DESIGN-<slug>/design.md`. Role README, bundle support and artifact paths do not qualify, and DOMAIN/OPS reject entrypoints.

Section 3.4:

4. **Reconcile document side**: Replaces **Document side**. Every `reconcile.md` target is a document unless its resolution is `waived` or it is not entrypoint-bearing. IF the target file does not exist and its counterpart across the archive boundary (the same remainder with the docs-root `_archive/` segment added or removed) is an indexed document, THEN derivation MUST bind that counterpart. Otherwise a target that is not an indexed document MUST be skipped as `missing-doc` or `not-a-document`, as today. Completed bundles are never rewritten.

## CAP-VIEW-repository-viewer

Add to section 4.5:

20. **Archived formal documents**: WHEN a formal document or its supporting file lives under an archive, the viewer MUST classify its book group, area, namespace, artifact status and support ownership by its logical path, and read each file at its physical path.

In section 5, rewrite the **Discovery** bullet to discover `docs/roadmap/MS-*.md`, `docs/_archive/roadmap/MS-*.md`, `docs/packages/<name>/roadmap/MS-*.md` and `docs/packages/<name>/_archive/roadmap/MS-*.md`. Rewrite the archived-milestone discovery paragraph: replace "reserved flat archive directories" with each docs root's `_archive/roadmap/`. The checks stay `test_namespace_roadmap.py` and `milestones.test.ts`.

## CAP-DOCS-namespaces

In section 3.4, replace "check its `roadmap/` (with its flat `_archive/`)" with "check its `roadmap/` and its `_archive/` (`CAP-DOCS-document-model` Milestone placement and **Archive placement**)". Add the archive's kind directories to the list of directories the rules check.

## CAP-HARN-agent-guidance

In the milestone storage paragraph, done and dropped milestones go to `<docs-root>/_archive/roadmap/` instead of "that root's flat `_archive/`". Close, drop and reopen keep one commit each, and a destination collision still stops without overwriting.

## CAP-DLV-proposal-planning

In the `milestone` row of the proposal field table (section 4), replace "in that root's flat _archive/" with the docs-root archive path.

## Decisions

Add a pointer to each of the three ADRs when `PADR-docs-root-archive-placement` is promoted. Each pointer repeats that PADR's "Supersedes in part" statement:

- `ADR-roadmap-and-milestones-ledger`, at the **Flat archive** clause.
- `ADR-namespace-milestone-roots`, at the namespace placement clause.
- `ADR-viewer-namespace-roadmap-discovery`, at the discovery clause.

## Roadmap migration

Move the ten files under `docs/roadmap/_archive/` to `docs/_archive/roadmap/` with `git mv`. Keep every filename, ID, alias, status, `depends_on` and completion assertion byte-identical apart from the path. Remove the empty `docs/roadmap/_archive/`. Update `docs/roadmap/README.md` to the new archive path.

Make one migration commit containing the renames and the milestone-specific changes:

- the placement predicate, `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py`;
- both viewer roadmap readers;
- the proposal roadmap reader, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/roadmap.py`;
- the Backlog guidance;
- the milestone tests.

Reverting that one commit then restores the current milestone layout without touching the Living Spec archive.

## Non-Living-Spec changes (for Development scope)

These files change with the drafts but are not Living Spec targets:

- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`: in the retirement bullet, add the move into the archive.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja` and `milestone-completion.md`: change the archive paths.
- The `id_convention` and `spec_format` rule guides.
- The READMEs of `devkit-docs`, `devkit-spec` and `devkit-viewer`.
- The tracked built viewer asset under `packages/devkit-viewer/src/devkit_viewer/static/assets/`.

`MAT-archive-planning-evidence` lists each reader and test.
