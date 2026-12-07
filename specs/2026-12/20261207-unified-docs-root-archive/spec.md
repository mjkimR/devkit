---
id: SPEC-unified-docs-root-archive
title: Unify archives at each docs root
summary: Archive retired Living Spec documents and closed milestones under each docs root so current directories stay easy to browse while historical citations still resolve.
status: planned
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-unified-docs-root-archive] Unify archives at each docs root

## 1. Problem Statement & Motivation

Handed off from proposal PROP-unified-docs-root-archive on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-unified-docs-root-archive`
- Target Docs Blueprint: `PROP-unified-docs-root-archive-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

An agent browsing a kind directory or running a scoped text search should find the current documents. An agent following an old decision should still be able to open the cited contract in the checkout. The document model already hides retired capabilities, use cases, UX, architecture, design, domain and operations documents from default browsing, and keeps their IDs resolvable (`CAP-DOCS-document-model#terminal-statuses`). A default listing filter cannot remove these files from a directory listing or a raw text search.

Archive the original file under its own docs root. A capability moved out of `docs/capabilities/` then drops out of a search limited to that directory. Its declared ID, aliases and rule slugs still lead to the same text. An unfiltered repository-wide search still finds its contents.

Milestones already keep history apart, but under another convention: each roadmap root has a flat `_archive/` (`ADR-roadmap-and-milestones-ledger`). This proposal moves both to one archive per docs root.

At Planning HEAD no Living Spec document is retired. The only content to migrate is the ten done milestones in `docs/roadmap/_archive/` (`MAT-archive-planning-evidence`).

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Unify archives at each docs root so that system capabilities are extended.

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

Planning settled every question; the Planning decisions section records the outcome.

1. Should `RULE-id-convention` require both directions of the placement invariant for Living Specs (retired under the archive, planned or active outside it), or permit an explicitly retained in-place document? **Settled by the user: both directions, as for milestones.**
2. Which operation owns a move and its inverse? Compare explicit `retire`, `archive` and `restore` commands with workflow-driven moves or fix tooling. Determine how a collision or interrupted move leaves a retryable state. **Settled: `ADR-archive-moves-by-author`.**
3. Which evidence identifies the original document when a legacy reconcile path was reused or matches both an active and an archived candidate? Define the diagnostic when identity cannot be established. **Settled: `ADR-docs-root-archive-placement`, by a deterministic counterpart path.**
4. How should the move discover and repair incoming links and links from a bundle to files elsewhere in the repository, such as `../../../../packages/...` (`DESIGN-proposal-handoff`)? Distinguish links tooling can repair from those that need review. **Settled: `ADR-archive-moves-by-author`.**
5. Can the roadmap migration ship and roll back independently after the logical-path contract lands? Compare a final migration wave in this spec with a separately verifiable proposal. **Settled by the user: the final wave of this proposal, landing as one commit that can be reverted on its own.**
6. What evidence permits an explicit purge of an unimplemented planned document, or a same-prefix replacement that absorbs an old ID as an alias? **Settled: out of scope. Deletion stays governed as today.**

### 3. Proposed Design & Impact

`target-docs.md` holds the rule drafts and their owner documents.

**Path and identity.**

- Placement:
  - A retired `CAP`, `UC`, `UX`, `ARCH`, `DESIGN`, `DOMAIN` or `OPS` document MUST live at `<docs-root>/_archive/<kind-directory>/<original remainder>`.
  - A planned or active document MUST NOT live under `_archive/`.
  - Milestones follow the same rule: done or dropped under `<docs-root>/_archive/roadmap/`.
  - An archive holds only the seven kind directories and `roadmap/`. Any other indexed document under it is misplaced.
- Every area, bundle and filename below the kind directory is kept.
- Global files use `docs/_archive/`, and a registered namespace uses `docs/packages/<name>/_archive/`. Namespace membership follows the physical docs root (`CAP-DOCS-namespaces` 3.2).

The *logical path* of a file under `<docs-root>/_archive/<directory>/`, for one of those eight directories, is its physical path with that `_archive/` segment removed. Every other path is its own logical path. `docs/_archive/packages/...` therefore never maps into a namespace.

- Kind, area, bundle, layout grammar and entrypoint eligibility are judged on the logical path.
- Reads, returned paths, reported locations and viewer blobs use the physical path.
- A new helper computes the logical path. `unnamespaced` (`packages/devkit-docs/src/devkit_docs/base/layout.py:40`) stays unchanged because it also feeds the scope of planned rules.

**Index and governance.** The index needs no change: it already walks `docs/` recursively and derives kind from the ID prefix (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:137`). Archived IDs, aliases, incoming references, `#rule` resolution and status-based history in list and search keep working.

Today `RULE-id-convention` and `RULE-spec-format` select only fixed kind directories (`packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py:397`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py:331`). After the change:

- Both rules scan the archive at every supported docs root and check each file against its logical layout.
- An archived document gets the same findings and fixes as its in-place counterpart.
- A new non-fixable `RULE-id-convention` error reports placement that disagrees with status in either direction, and any document under an archive outside the eight directories. This rule ships to consumer projects: a consumer that keeps a retired document in place gets that error and moves the file.
- Entrypoint eligibility (`packages/devkit-docs/src/devkit_docs/features/governance/services/entrypoint_paths.py:27`) uses the logical path, so a retired document keeps its entrypoint checks.

Only whole archived documents keep their rule slugs. A rule replaced inside an active capability is deleted when its `Replaces` draft is delivered (`ADR-planned-direction-placement`). Archive placement does not change that.

**Moves and support.** The author moves the document with `git mv` in the commit that sets or clears its terminal status (`ADR-archive-moves-by-author`).

- A `DESIGN-<slug>/` bundle moves whole. A DOMAIN or OPS document moves with its adjacent `<ROLE-ID>/artifacts/` subtree.
- Relative links that cross the moved boundary are repaired in the same commit, and `RULE-markdown-link` reports any that remain broken.
- `--fix` repairs only Markdown targets with a unique basename. Links to source files, such as those in `DESIGN-proposal-handoff`, are repaired by hand.
- `git mv` refuses an existing file destination. Given an existing directory, it moves the source into that directory, so the author first confirms the destination path does not exist and creates its parent. `RULE-id-convention` reports the nested bundle or duplicate ID a missed check leaves.
- Links in historical files (completed spec bundles outside `feedback/`, done and dropped milestones) and materials stay as written, as for renames.
- A partial move stays visible in `git status` and in the placement check.

No archive or restore command is added, and no fix moves a file.

**Spec compatibility.** `reconcile.md` keeps `file` as the historical path, and no entry gains an `id`. When a target file is missing, `devkit spec entrypoints derive` binds its counterpart across the archive boundary, in either direction (`packages/devkit-spec/src/devkit_spec/features/entrypoints/services/derive.py:89`).

The counterpart is unambiguous: both paths would carry the same filename-derived ID, and `RULE-id-convention` already reports duplicates. Derive counts a bound document once per bundle, even when the bundle lists both its legacy and archived paths. The replacement of `CAP-TRACE-code-entrypoints#document-side` restates every clause still in force. Completed bundles are never rewritten. At Planning HEAD the only completed targets that move are four milestone paths. Derive already skips them because milestones are not entrypoint-bearing.

**Viewer.** `localDocsPath`, `bookGroup`, `isArtifactPath` and `formalArea` classify a document by its logical path (`packages/devkit-viewer/frontend/src/api/identity.ts:13`, `packages/devkit-viewer/frontend/src/api/documents.ts:341`). `supportRoot` and every blob read keep the physical path.

Verify Book grouping, area, namespace, history filtering, ID navigation and support attachment at the global and package roots. Regenerate the tracked built asset under `packages/devkit-viewer/src/devkit_viewer/static/assets/`.

**Roadmap migration.** Done and dropped milestones live at `<docs-root>/_archive/roadmap/MS-<slug>.md`. Planned and active ones stay at `<docs-root>/roadmap/MS-<slug>.md`.

Move the ten tracked files from `docs/roadmap/_archive/`. `git ls-files 'docs/roadmap/_archive/MS-*.md' | wc -l` counts 10 at Planning HEAD. Each file keeps its filename, ID, aliases, status, dependencies and completion assertions.

Projects that consume devkit keep their milestones at the legacy `<docs-root>/roadmap/_archive/` until they move them. The viewer roadmap readers and the proposal roadmap reader therefore also discover that legacy path, and `RULE-id-convention` reports each such milestone as misplaced whenever the file is among the run's targets (every file in a whole-workspace run). A done milestone is otherwise history and checked only when explicitly targeted, so this rule needs that exemption. Placement stays required, and no milestone disappears from view after an upgrade.

The final wave lands as one migration commit. It holds the renames, the milestone-specific rules, and every file that states the milestone archive path (`target-docs.md`, Roadmap migration). Among them:

- the placement predicate (`packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py:8`), the `RULE-id-convention` milestone remediations, and the milestone history marker in the index, which then covers only the milestone's own file;
- the milestone template, the two rule guides, the regenerated built viewer asset, and the milestone sections of the Living Spec documents;
- both viewer roadmap readers (`packages/devkit-viewer/src/devkit_viewer/features/browse/repositories/worktree.py:190`, `packages/devkit-viewer/frontend/src/api/milestones.ts:10`);
- the proposal roadmap reader (`packages/devkit-spec/src/devkit_spec/features/proposals/usecases/roadmap.py:26`);
- the Backlog close, drop and reopen guidance (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja:80`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md:29`);
- the milestone tests.

Reverting that commit restores today's milestone layout, readers, rules and documentation without touching the Living Spec archive. The general archive rules stay in force; they require no milestone to move. Since the readers also discover the legacy path, no milestone is hidden while files and readers disagree.

Tests cover history enumeration, dependency resolution, placement and reopening at both roots. Supersede in part only the archive-placement clauses of `ADR-roadmap-and-milestones-ledger`, `ADR-namespace-milestone-roots` and `ADR-viewer-namespace-roadmap-discovery`.

**Size and sequence.** `L`: three dependent waves (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`, size estimates).

1. The logical-path helper and its identity cases at both roots.
2. Independent bundles against that helper: governance and placement, derive compatibility, the Python viewer reader, and the TypeScript viewer classifiers.
3. The milestone migration commit and an end-to-end check of the migrated checkout.

High Development effort covers a distributed rule contract that consumer projects run, coordinated readers and migration safety.

**Scope Excluded.**

- Archive, restore or purge commands, and any fix that moves a file.
- Deletion rules: permanent deletion stays governed as today. The Doc-first lane deletes planned documents, and `RULE-document-reference` reports an unresolved ID even in historical documents.
- Automatic deletion during hygiene.
- Bulk edits to completed spec bundles.
- An `id` field in reconcile targets.
- Lifecycle changes for ADRs, proposals, feedback or materials.

### 4. Lifecycle & Retirement Criteria

Advance to acceptance after Planning settles the open decisions, records the placement change and demonstrates a safe migration order. Hand the accepted proposal to Development through the proposal workflow. If the proposal is rejected, retire the draft through Backlog. Keep the rejection rationale when it represents a lasting decision (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md:109`).

Delivery is complete when each of the following passes:

- **Placement in this repository**: `devkit rules check` reports no placement error on the migrated checkout.
- **Milestone migration**: `git diff --find-renames=100% --name-status <parent> <migration commit> -- docs/roadmap docs/_archive` lists ten `R100` rows from `docs/roadmap/_archive/` to `docs/_archive/roadmap/`.
- **Governance fixtures** (`id_convention` and `spec_format` rule tests) at the global root and at a namespace root:
  - a malformed archived document reports the same finding as in place;
  - placement errors are reported in both directions;
  - a document outside the archivable directories is reported;
  - a legacy-archived milestone is reported in a whole-workspace run but stays indexed, and a staged run that does not touch it reports nothing;
  - a done milestone that was not moved leaves neighbouring active milestones checked.
- **Identity**: a resolve test on an archived capability returns its physical path and resolves a `<CAP ID>#<slug>` citation to the archived rule.
- **Derive**: a derive test where a completed bundle's legacy target moved to the archive binds the same document once.
- **Viewer**:
  - formal-document tests classify an archived design and keep its support files attached;
  - milestone tests discover the new, namespace and legacy archive paths.

### Planning decisions

- **Placement and identity**: `ADR-docs-root-archive-placement`.
  - One `<docs-root>/_archive/<kind-directory>/` convention covers the seven Living Spec kinds and milestones.
  - Layout is judged on the logical path, and the index is unchanged.
  - The user decided (q1) that placement is required in both directions, as for milestones.
  - It supersedes in part three ADRs. The draft had missed `ADR-viewer-namespace-roadmap-discovery`.
- **Moves**: `ADR-archive-moves-by-author`.
  - The author runs `git mv` in the commit that changes the status, guarded by the `RULE-id-convention` placement check and `RULE-markdown-link`.
  - No command is added, and no fix moves a file.
  - Evidence: the Q2 table in `MAT-archive-planning-evidence`.
- **Roadmap sequencing**: the user decided (q2) that the migration stays in this proposal as its final wave and lands as one commit that can be reverted on its own.
- **Legacy reconcile identity (Q3)**: derive maps a missing target to its counterpart path. The draft's optional reconcile `id` is dropped. A reused legacy path cannot coexist with its archived counterpart without a duplicate-ID error, so no new diagnostic is needed.
- **Links (Q4)**: the mover repairs links. `RULE-markdown-link` and `RULE-document-reference` are the checks, and no link-rewrite tooling is added.
- **Purge (Q6)**: out of scope.
- **Milestone path mapping**: for every kind, placement is the logical layout, and a file is archived exactly when its status is terminal. A plain strip fed into the current milestone predicate would reject every migrated file, so the predicate changes in the migration commit.
- **Challenger round 1 folds** (`challenger-01`):
  - legacy milestone discovery for upgraded projects;
  - the complete migration commit list;
  - an honest destination check in place of the `git mv` collision claim;
  - archive-directory and logical-path bounds;
  - the full restatement of `CAP-TRACE-code-entrypoints#document-side`;
  - the same-kind rename sentence kept;
  - historical files exempt from link repair;
  - rule IDs for every placement behavior;
  - checkable delivery criteria;
  - the namespace milestone history prefix;
  - `RULE-traceability-link` added to the logical-path readers;
  - the relocation batch clause added to the supersession.
- **Challenger round 2 folds** (`challenger-02`):
  - milestone placement and duplicate-ID errors reported even though done milestones are history;
  - a history marker that covers only the milestone's own file;
  - milestone clauses split into rules the migration commit delivers;
  - README and `next-work.md` milestone sentences moved into that commit;
  - the unneeded legacy member-resolution line dropped.
- **Challenger round 3 folds** (`challenger-03`):
  - archive moves limited to Living Spec documents; milestone moves stay in the milestone rule and guidance that the migration commit delivers;
  - the milestone error exemption bounded by the run's targets, as the `RULE-spec-lifecycle` exception is;
  - the explicit-targeting sentence for milestone history given that exception;
  - the `Replaces` draft of `CAP-DOCS-document-model#historical-documents` dropped, so the rule keeps its slug and number;
  - the PADR's statements about the history rule and the index qualified;
  - the revert claim narrowed: the promoted ADR's milestone clauses need a superseding decision if a revert is kept.
- **Corrected citations**: the Backlog close guidance is at `milestone-completion.md:29`. The size rubric is cited from its source bundle, not from the projected `.agents/` copy.

