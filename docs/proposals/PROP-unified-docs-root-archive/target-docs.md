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

Two PADRs govern these drafts: `PADR-docs-root-archive-placement` decides the layout, and `PADR-archive-moves-by-author` decides who moves a file. The user decided that placement holds in both directions for every archivable kind, as it already does for milestones.

Drafts cite a rule that does not exist yet as `<CAP ID>` followed by its slug in a separate code span, for example CAP-DOCS-document-model `#archive-placement`. `RULE-document-reference` reports a whole `<CAP ID>#<slug>` code span whose rule is only drafted (`FB-draft-rule-citation-flagged-in-target-docs`). Development writes the delivered rules and then cites them in the whole-ID form.

Terms:

- The *archivable directories* are the seven Living Spec kind directories (`capabilities`, `usecases`, `ux`, `architecture`, `designs`, `domain`, `operations`) and `roadmap`.
- A *docs root* is `docs/` or a registered namespace's `docs/packages/<name>/`.
- The *archive* is `<docs-root>/_archive/`.

## CAP-DOCS-document-model

Add these rules to section 3.1 after **Living Spec status**:

1. **Archive placement**: WHILE a capability, use case, UX, architecture, design, domain or operations document has `status: retired`, the document MUST live at `<docs-root>/_archive/<directory>/<remainder>`. Here `<directory>` is its kind directory and `<remainder>` its path below that directory. `RULE-id-convention`
2. **Current placement**: WHILE a capability, use case, UX, architecture, design, domain or operations document or a milestone has `status: planned` or `active`, the document MUST NOT live under an archive. `RULE-id-convention`
3. **Archive directories**: An archive MUST hold only archivable directories. Any indexed document elsewhere under an archive is misplaced. `RULE-id-convention`
4. **Logical path**: WHEN a path lies under `<docs-root>/_archive/<directory>/` for an archivable `<directory>`, its logical path MUST be that path with the `_archive/` segment removed. Every other path is its own logical path. These judgments MUST use the logical path: layout, kind directory, area, bundle and entrypoint eligibility in `RULE-id-convention`, `RULE-spec-format`, `RULE-traceability-link` and `RULE-code-entrypoints`, entrypoint derivation, roadmap discovery and the viewer classifiers. Every read, returned path and reported location MUST use the physical path.
5. **Archive moves**: WHEN a change sets or clears a terminal status of a document of the seven Living Spec kinds or a milestone, the same change MUST move the document across the archive boundary. It moves a design bundle whole, and a domain or operations document with its `<ROLE-ID>/artifacts/` subtree. The filename, ID and aliases stay the same.
6. **Archive link repair**: WHEN a change moves a document or bundle across the archive boundary, the same change MUST repair every relative Markdown link of a current file that crosses the moved boundary, in either direction. Historical files (completed spec bundles outside `feedback/`, done and dropped milestones) and materials stay as written, as for renames. `RULE-markdown-link`
7. **Milestone archive placement**: WHILE a milestone has `status: done` or `dropped`, the milestone MUST live at `<docs-root>/_archive/roadmap/MS-<slug>.md`. `RULE-id-convention`
8. **Historical documents and placement**: Replaces **Historical documents**.
   - The files of a spec bundle (`specs/<YYYY-MM>/<bundle>/...`) whose `spec.md` has `status: completed` are historical: work history kept in place. Browsing and search MUST hide them unless `--history` is passed, and the rules check them only when they are named as explicit targets.
   - The bundle's `feedback/` directory is the exception. Observations may remain open after the bundle completes, so its feedback MUST NOT become historical through the bundle's status (`SPEC-open-feedback-and-progress`). Open feedback stays current, and feedback of a terminal status is historical by CAP-DOCS-document-model `#terminal-statuses`.
   - Milestones whose status is done or dropped are also historical: hidden from browsing and search by default, resolvable, and available with `--history`. The rules check them only when explicitly targeted, except that CAP-GOV-spec-rules `#milestone-placement-errors` reports their placement and duplicate-ID errors on every run.
   - A history marker covers only the milestone's own file.
   - A user-decided merge into a broader theme milestone MAY delete a milestone. Its ID then resolves as an alias of the theme (`ADR-roadmap-and-milestones-ledger`).
9. **Archive move destination**: WHEN an author moves a file or directory across the archive boundary, the author MUST first confirm that the destination path does not exist, and create its parent directory. IF the destination exists, THEN the move MUST stop without writing. A nested bundle or duplicate ID left by a missed check is reported by `RULE-id-convention`.

Leave `CAP-DOCS-document-model#terminal-statuses`, `#identity` and `#location` unchanged. **Milestone archive placement** and **Historical documents and placement** belong to the migration commit (Roadmap migration below). The index already walks the archive. An archived document keeps its identity, aliases, references and status-derived history.

Make three prose changes:

- In the summary, replace "flat terminal milestone storage" with docs-root archive placement.
- In the section 3.3 retirement prose, add one sentence: retirement moves the document into its root's archive (CAP-DOCS-document-model `#archive-placement`).
- Keep the sentence "Same-kind rename/root move carries the bundle or artifact subtree and repairs ordinary links", and append: "an archive move follows CAP-DOCS-document-model `#archive-moves`, `#archive-link-repair` and `#archive-move-destination`."

Rewrite the **Milestone placement** section as follows:

- A milestone belongs to one docs root.
- Planned and active milestones use `<docs-root>/roadmap/MS-<slug>.md`. Done and dropped milestones use `<docs-root>/_archive/roadmap/MS-<slug>.md`, with the same filename, ID and aliases (CAP-DOCS-document-model `#milestone-archive-placement`, `ADR-namespace-milestone-roots`).
- A done or dropped milestone still at the legacy `<docs-root>/roadmap/_archive/MS-<slug>.md` stays indexed and discoverable, and is reported as misplaced.
- Other nesting stays invalid, as does a roadmap directory under an unregistered `docs/packages/<name>/`.
- The checks stay `RULE-id-convention` and `test_milestones.py`.

In the section 3.2 kind table, set the `MS` row to `<docs-root>/roadmap/MS-<slug>.md` (planned/active) or `<docs-root>/_archive/roadmap/MS-<slug>.md` (done/dropped), in the migration commit. Below the table, add one sentence: a retired document of the seven Living Spec kinds keeps its row's layout under `<docs-root>/_archive/` (CAP-DOCS-document-model `#archive-placement`).

## CAP-GOV-spec-rules

Add these rules to section 3.4 `RULE-id-convention`:

1. **Archive scope**: `RULE-id-convention` MUST check the files under every archivable directory of each supported docs root's archive against the layout of their logical path (CAP-DOCS-document-model `#logical-path`), with the findings and fixes it gives the same file in place.
2. **Placement by status**: IF a document's location violates CAP-DOCS-document-model `#archive-placement`, `#current-placement` or `#archive-directories`, THEN `RULE-id-convention` MUST report a non-fixable error naming the expected physical path, in addition to the file's other findings.
3. **Milestone placement errors**: IF a done or dropped milestone violates CAP-DOCS-document-model `#milestone-archive-placement`, which includes a milestone still at the legacy `<docs-root>/roadmap/_archive/`, or two milestone files declare one ID, THEN `RULE-id-convention` MUST report a non-fixable error on every run, targeted or not. A placement remediation names `<docs-root>/_archive/roadmap/MS-<slug>.md`. This rule belongs to the migration commit.

Add a rule to section 3.5 `RULE-spec-format`:

5. **Archive in scope**: `RULE-spec-format` MUST check the Markdown files under every archivable directory of each supported docs root's archive, with the scope exclusions and checks of their logical directory.

Further edits:

- In section 3.5, extend the **Scope** bullet with the archive directories.
- In the migration commit, replace the placement sentence of the **Milestone validation contract** with citations of CAP-DOCS-document-model `#milestone-archive-placement` and `#current-placement` and of CAP-GOV-spec-rules `#milestone-placement-errors`. Keep "Placement checks never move files".
- In section 3.1, update the `RULE-id-convention` catalog row to name archive placement.
- Leave the Scope Excluded line "no fix ever moves or renames a file" unchanged.
- In the `RULE-spec-format` guide, state that a **Legacy status fix** from `deprecated` to `retired` leaves the file in place. CAP-GOV-spec-rules `#placement-by-status` then reports the move, which the author performs by CAP-DOCS-document-model `#archive-moves`.

## CAP-TRACE-code-entrypoints

Section 3.1:

5. **Entrypoint-bearing paths**: Replaces **Entrypoint-bearing documents**. The entrypoint-bearing documents MUST be the Markdown files whose logical path (CAP-DOCS-document-model `#logical-path`) lies under `capabilities/` or `usecases/` of a docs root (`docs/` or a namespace's `docs/packages/<name>/`, `CAP-DOCS-namespaces`), and design bundle anchors whose logical path is `designs/<area>/DESIGN-<slug>/design.md` (`ADR-area-scoped-design-bundles`). Role README, bundle support and artifact paths MUST NOT qualify. DOMAIN and OPS reject entrypoints.

Section 3.4:

4. **Reconcile document side**: Replaces **Document side**. Every `reconcile.md` target (the shape `RULE-reconcile-contract` checks: `targets` of `file` and `resolution`) MUST be a document unless its resolution is `waived` or it is not entrypoint-bearing.
   - IF the target file does not exist and its counterpart across the archive boundary exists, THEN derivation MUST use the counterpart. The counterpart keeps the remainder below the archivable directory and adds or removes the docs-root `_archive/` segment.
   - A target or counterpart that is not an indexed document MUST be skipped as `missing-doc` (no such file) or `not-a-document`. `not-a-document` covers an existing file without an ID, with malformed frontmatter, a `README.md` or a template.
   - Eligibility MUST come from the docs core's `entrypoint_bearing` policy on the logical path. A design bundle's `design.md` anchor participates. DOMAIN/OPS, README, bundle support and artifact paths MUST be skipped as `not-entrypoint-bearing`.
   - Each bound document MUST count once per bundle, even when the bundle lists both its legacy and its archived path.
   - Completed bundles MUST NOT be rewritten.

## CAP-VIEW-repository-viewer

Add this rule to section 4.5:

20. **Archived formal documents**: WHEN a formal document or its supporting file lies under an archive, the viewer MUST classify its book group, area, namespace, artifact status and support ownership by its logical path (CAP-DOCS-document-model `#logical-path`), and read each file at its physical path.

In section 5:

- Rewrite the **Discovery** bullet to discover these paths:
  - `docs/roadmap/MS-*.md`
  - `docs/_archive/roadmap/MS-*.md`
  - `docs/packages/<name>/roadmap/MS-*.md`
  - `docs/packages/<name>/_archive/roadmap/MS-*.md`
  - the legacy `docs/roadmap/_archive/MS-*.md` and `docs/packages/<name>/roadmap/_archive/MS-*.md`, so that an upgraded project whose milestones have not moved loses none
- In the archived-milestone discovery paragraph, replace "reserved flat archive directories" with each docs root's `_archive/roadmap/` and the legacy roadmap archive.
- The checks stay `test_namespace_roadmap.py` and `milestones.test.ts`.

## CAP-DOCS-namespaces

In section 3.4, replace "check its `roadmap/` (with its flat `_archive/`)" with "check its `roadmap/` and its `_archive/` (CAP-DOCS-document-model `#archive-placement`)". Add the archive's kind directories to the list of directories the rules check. This section holds no rule IDs.

## CAP-HARN-agent-guidance

In the milestone storage paragraph, which holds no rule IDs:

- Done and dropped milestones move to `<docs-root>/_archive/roadmap/` instead of "that root's flat `_archive/`".
- Close, drop and reopen each keep one commit.
- A destination collision stops without writing, per CAP-DOCS-document-model `#archive-move-destination`.

## CAP-DLV-proposal-planning

In the migration commit, replace "in that root's flat _archive/" in the `milestone` row of the proposal field table (section 4) with the docs-root archive path.

## Decisions

When `PADR-docs-root-archive-placement` is promoted, add a pointer to each of the three ADRs it supersedes in part. Each pointer repeats that PADR's statement:

- `ADR-roadmap-and-milestones-ledger`: at the **Flat archive** clause and at the relocation batch ordering clause.
- `ADR-namespace-milestone-roots`: at the namespace placement clause.
- `ADR-viewer-namespace-roadmap-discovery`: at the discovery clause.

## Roadmap migration

Move the ten files under `docs/roadmap/_archive/` to `docs/_archive/roadmap/` with `git mv`. Keep every filename, ID, alias, status, `depends_on` and completion assertion, so each file is a 100% rename. Remove the empty `docs/roadmap/_archive/`.

One migration commit holds the renames, the milestone-specific rules, and every file that states the milestone archive path:

- CAP-DOCS-document-model `#milestone-archive-placement`, `#historical-documents-and-placement`, the Milestone placement section and the `MS` kind row;
- CAP-GOV-spec-rules `#milestone-placement-errors` and the Milestone validation contract;
- the milestone sentences of CAP-DOCS-namespaces, CAP-VIEW-repository-viewer section 5, CAP-HARN-agent-guidance and CAP-DLV-proposal-planning;

- the placement predicate in `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py`;
- the `RULE-id-convention` milestone remediation strings in `id_convention.py`;
- the milestone history marker in `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py` (`_prefix`): it covers only the milestone's own path. Completed spec bundles keep the three-segment prefix. Fixtures cover a namespace milestone and a done milestone that was not moved.
- both viewer roadmap readers, the proposal roadmap reader `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/roadmap.py`, and the regenerated built viewer asset;
- the milestone template `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/milestone.md`, and `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`;
- the milestone sentences of the READMEs of `devkit-docs`, `devkit-spec` and `devkit-viewer`;
- the `id_convention` and `spec_format` rule guides;
- the Backlog guidance `backlog.md.jinja` and `milestone-completion.md`;
- `docs/roadmap/README.md` and `docs/development/reference/viewer.md`;
- the milestone tests.

Reverting that commit restores today's milestone layout, readers, rules and documentation. The general archive rules stay in force after a revert. They mention `roadmap` only to permit it as an archive directory and to define its logical path, and nothing in them requires a milestone to move. The promoted PADR's milestone supersession statements also stay in force after a revert. Because the readers also discover the legacy path, a revert hides no milestone.

## Non-Living-Spec changes (for Development scope)

Outside the migration commit, these files change:

- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`: its retirement bullet adds the move into the archive, the destination check and the link repair.
- The Living Spec archive sentences of the READMEs of `devkit-docs`, `devkit-spec` and `devkit-viewer`.

`MAT-archive-planning-evidence` lists each reader and test. `traceability_link.py` (`RULE-traceability-link`) joins the readers that use the logical path.
