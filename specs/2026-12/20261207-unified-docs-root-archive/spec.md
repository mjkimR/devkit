---
id: SPEC-unified-docs-root-archive
title: Unify archives at each docs root
summary: Archive retired Living Spec documents and closed milestones under each docs root so current directories stay easy to browse while historical citations still resolve.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-namespaces, CAP-GOV-spec-rules, CAP-TRACE-code-entrypoints, CAP-VIEW-repository-viewer, CAP-HARN-agent-guidance, CAP-DLV-proposal-planning]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-unified-docs-root-archive] Unify archives at each docs root

## 1. Problem Statement & Motivation

Handed off from proposal PROP-unified-docs-root-archive on 2026-12-07.

- **Preserved Materials**: `docs/materials/2026-12/20261207-unified-docs-root-archive` (`MAT-archive-planning-evidence`)
- **Target Docs Blueprint**: `PROP-unified-docs-root-archive-target` (Living Spec targets for the plan and `reconcile.md`)
- **Decisions**: `ADR-docs-root-archive-placement` (placement, logical path, identity) and `ADR-archive-moves-by-author` (authored `git mv` under checks)

An agent browsing a kind directory or running a scoped text search should find the current documents. An agent following an old decision should still be able to open the cited contract in the checkout. The document model hides retired capabilities, use cases, UX, architecture, design, domain and operations documents from default browsing and keeps their IDs resolvable (`CAP-DOCS-document-model#terminal-statuses`). A listing filter cannot remove a file from a directory listing or a raw text search.

A retired document therefore moves to `<docs-root>/_archive/<kind-directory>/<remainder>`, where `<docs-root>` is `docs/` or a registered namespace's `docs/packages/<name>/`. Its ID, aliases and rule slugs still resolve, and an unfiltered repository-wide search still finds its text. Milestones already keep history apart under another convention, a flat `_archive/` in each roadmap root (`ADR-roadmap-and-milestones-ledger`). This spec moves both to one archive per docs root. At the handoff head no Living Spec document is retired. The only content to migrate is the ten done milestones in `docs/roadmap/_archive/`.

## 2. User Stories

- **US-1**: As an agent browsing or searching a kind directory, I want retired documents and closed milestones kept out of it, so that I read only current contracts.
- **US-2**: As an agent following a historical citation, I want an archived document's ID, aliases, `#rule` slugs and reconcile targets to keep resolving, so that history stays navigable.
- **US-3**: As a maintainer of a consumer project, I want the governance rules to report placement that disagrees with status and to check archived documents as they check current ones, so that the archive stays consistent without a move command.
- **US-4**: As a viewer user, I want archived formal documents and milestones classified and discovered as before, so that nothing disappears from view after an upgrade.

## 3. Non-Goals

1. **Scope Excluded**:
   - Archive, restore or purge commands, and any rule fix that moves a file. Moves are authored `git mv` (`ADR-archive-moves-by-author`).
   - Deletion rules: permanent deletion stays governed as today.
   - Automatic deletion during hygiene.
   - Bulk edits to completed spec bundles. Their reconcile targets keep the historical path.
   - An `id` field in reconcile targets.
   - Lifecycle changes for ADRs, proposals, feedback or materials. They are never archived.
   - Changes to the document index walk, ID derivation or namespace resolution. The index already walks the archive.
   - Link-rewrite tooling. `RULE-markdown-link` and `RULE-document-reference` stay the checks.

## 4. Acceptance Criteria & Behavioral Contracts

The *archivable directories* are `capabilities`, `usecases`, `ux`, `architecture`, `designs`, `domain`, `operations` and `roadmap`. The *archive* of a docs root is `<docs-root>/_archive/`.

### [AC-01] Logical path at both docs roots
- **Given** the paths `docs/_archive/capabilities/a/CAP-A-x.md`, `docs/packages/pkg/_archive/designs/a/DESIGN-x/design.md`, `docs/_archive/packages/pkg/capabilities/a/CAP-A-x.md`, `docs/_archive/decisions/ADR-x.md`, `docs/roadmap/_archive/MS-x.md` and `docs/capabilities/a/CAP-A-x.md`
- **When** the logical-path helper maps each path, and the counterpart helper maps each one
- **Then** the first two lose exactly their `_archive/` segment and the other four are returned unchanged; the counterpart of the first, second and sixth adds or removes the docs-root `_archive/` segment, and the third, fourth and fifth have no counterpart

### [AC-02] Archived identity resolves at the physical path
- **Given** a retired capability declaring the rule slug `old` at `docs/_archive/capabilities/a/CAP-A-old.md`
- **When** devkit docs resolve runs for CAP-A-old and a current document cites CAP-A-old#old
- **Then** resolve exits `0` and prints `path=docs/_archive/capabilities/a/CAP-A-old.md`, the citation resolves to the archived rule, and `RULE-document-reference` reports no violation for it

### [AC-03] Archived documents get the in-place findings
- **Given** a retired capability under the archive of `docs/` and of a registered namespace, whose `id` frontmatter disagrees with its file stem, and a capability there whose status is the legacy value `deprecated`
- **When** `devkit rules check` runs over the workspace
- **Then** `RULE-id-convention` reports the same fixable `id` mismatch and `RULE-spec-format` the same status finding they report for the same file in place, `devkit rules fix` repairs the `id` line without moving the file, and an archived design bundle keeps its support files owned by its anchor

### [AC-04] Placement disagreeing with status is an error in both directions
- **Given**, at `docs/` and at a registered namespace root, a retired capability in `capabilities/`, an active capability under `_archive/capabilities/` and a planned milestone under `_archive/roadmap/`
- **When** `devkit rules check` runs over the workspace
- **Then** `RULE-id-convention` reports one non-fixable placement error for each file naming its expected physical path (`<docs-root>/_archive/capabilities/<area>/<file>`, `<docs-root>/capabilities/<area>/<file>` or `<docs-root>/roadmap/<file>`), in addition to the file's other findings, and `devkit rules fix` moves no file

### [AC-05] Only archivable directories in an archive
- **Given** an indexed ADR at `docs/_archive/decisions/2026-12/20261207-x.md` and a capability at `docs/_archive/packages/pkg/capabilities/a/CAP-A-x.md`
- **When** `devkit rules check` runs over the workspace
- **Then** `RULE-id-convention` reports each file as misplaced under the archive with a non-fixable error

### [AC-06] Entrypoint eligibility uses the logical path
- **Given** a retired capability at `docs/_archive/capabilities/a/CAP-A-x.md` and a retired design at `docs/packages/pkg/_archive/designs/a/DESIGN-x/design.md`, each declaring an `entrypoints` path that does not exist, and a support file of that design bundle
- **When** `RULE-code-entrypoints` runs and `entrypoint_bearing` classifies the three paths
- **Then** both documents are entrypoint-bearing and reported for the missing path as they are in place, and the support file is not entrypoint-bearing

### [AC-07] Derive binds the counterpart across the archive boundary once
- **Given** a completed bundle whose `reconcile.md` targets `docs/capabilities/a/CAP-A-x.md`, which now lives only at `docs/_archive/capabilities/a/CAP-A-x.md`, a second bundle listing both paths, and a third target whose path and counterpart are both absent
- **When** `devkit spec entrypoints derive` runs
- **Then** the first bundle's pairs name the archived document at its physical path, the second bundle binds that document once, the third target is skipped as `missing-doc`, and no completed bundle file changes

### [AC-08] Viewer classifies archived formal documents by the logical path
- **Given** a retired design `docs/_archive/designs/a/DESIGN-x/design.md` with a support file `docs/_archive/designs/a/DESIGN-x/notes.md`, and the same bundle under `docs/packages/pkg/_archive/`
- **When** the viewer classifiers run
- **Then** `bookGroup` returns `Designs`, `formalArea` returns `a`, `isArtifactPath` is true only for the support file, the support file is attached to its anchor, and `supportRoot` and blob reads keep the physical path

### [AC-09] Milestone placement at the docs-root archive
- **Given**, at `docs/` and at a registered namespace root, a done milestone under `_archive/roadmap/`, a done milestone under the legacy `roadmap/_archive/`, a done milestone left in `roadmap/` and an active milestone in `roadmap/` with a heading token that disagrees with its ID
- **When** `devkit rules check` runs over the workspace, and again as a staged run touching only the active milestone
- **Then** the whole-workspace run reports no finding for the first milestone, one non-fixable placement error naming `<docs-root>/_archive/roadmap/MS-<slug>.md` for the legacy and the left-behind milestones, and the active milestone's heading finding, while every milestone stays indexed; the staged run reports only the active milestone's finding

### [AC-10] Milestone readers discover new, namespace and legacy archives
- **Given** milestones at `docs/roadmap/`, `docs/_archive/roadmap/`, `docs/roadmap/_archive/`, `docs/packages/pkg/roadmap/`, `docs/packages/pkg/_archive/roadmap/` and `docs/packages/pkg/roadmap/_archive/`
- **When** the Python viewer reader, the TypeScript roadmap discovery and the proposal roadmap reader (`--milestone`) read the repository
- **Then** both viewer readers return all six paths, `--milestone` accepts each of the six milestones, and `devkit docs list milestone` hides the done ones unless `--history` is given

### [AC-11] Roadmap migration in one revertable commit
- **Given** the ten done milestones tracked under `docs/roadmap/_archive/`
- **When** the migration commit lands
- **Then** `git diff --find-renames=100% --name-status <parent> <migration commit> -- docs/roadmap docs/_archive` lists exactly ten `R100` rows from `docs/roadmap/_archive/` to `docs/_archive/roadmap/`, the same commit carries every milestone-path reader, rule, template, guide and document, and `devkit rules check` on the migrated checkout exits `0` with no placement error

### [AC-12] Guidance states the archive move
- **Given** the `living-spec-writing` instruction and the Backlog close, drop and reopen guidance
- **When** an agent retires or restores a Living Spec document, or closes, drops or reopens a milestone
- **Then** the guidance directs one authored `git mv` across the docs-root archive boundary in the commit that changes the status, after confirming the destination does not exist and creating its parent, with link repair in the same commit, and the guidance contract tests pass

## 5. Settled Decisions

- Placement is required in both directions, for every archivable kind (user decision q1). `ADR-docs-root-archive-placement`.
- The roadmap migration is the final wave and lands as one commit of the ten `R100` renames plus every milestone-path consumer, revertable on its own (user decision q2).
- Moves are authored `git mv`; no archive, restore or purge command is added and no fix moves a file. `ADR-archive-moves-by-author`.
- Reconcile targets gain no `id`; derivation maps a missing target to its counterpart path.
- Projects that have not moved their milestones keep them discoverable at the legacy `<docs-root>/roadmap/_archive/`; `RULE-id-convention` reports each as misplaced whenever the file is among the run's targets.
- The milestone history marker covers only the milestone's own file.
- `unnamespaced` (`devkit_docs.base.layout`) stays unchanged because it also feeds the scope of planned rules.
- Purge is out of scope.

## 6. Source Feedback

None linked. The unit's own `feedback/` holds `FB-draft-rule-citation-flagged-in-target-docs` and `FB-historical-rule-citations-unchecked`, observations recorded during Planning; this spec fixes neither.
