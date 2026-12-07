---
id: PROP-unified-docs-root-archive
title: Unify archives at each docs root
summary: "Archive retired Living Spec documents and closed milestones under each docs root so current directories stay easy to browse while historical citations still resolve."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/documents/
priority: medium
size: L
planning_effort: high
dev_effort: high
boundaries:
  owns:
    - docs/
    - docs/decisions/
    - docs/roadmap/
    - packages/devkit-docs/
    - packages/devkit-spec/
    - packages/devkit-viewer/
  excludes:
    - docs/materials/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-unified-docs-root-archive] Unify archives at each docs root

## 1. Background & Hypothesis

An agent browsing a kind directory or running a scoped text search should find the current documents. An agent following an old decision should still be able to open the cited contract in the checkout. The document model already gives retired capabilities, use cases, UX, architecture, designs, domain and operations documents historical browsing behavior and resolvable IDs (`docs/capabilities/documents/CAP-DOCS-document-model.md:92`). A default listing filter cannot remove these files from a directory listing or a raw text search.

Archive the original file under its own docs root. For example, moving a capability out of `docs/capabilities/` removes it from a search limited to that directory. Its declared ID, aliases and rule slugs should still lead to the same text. An unfiltered repository-wide search will still find its contents.

## 2. Technical Spike Questions

1. Should `RULE-id-convention` require both directions of the placement invariant for Living Specs (retired under the archive, planned or active outside it), or permit an explicitly retained in-place document? Mandatory terminal placement for milestones is the comparison case (`docs/capabilities/governance/CAP-GOV-spec-rules.md:598`).
2. Which operation owns a move and its inverse? Compare explicit `retire`, `archive` and `restore` commands with workflow-driven moves or fix tooling. The docs command registry exposes lookup and inspection operations (`packages/devkit-docs/src/devkit_docs/cli.py:17`). Determine how a collision or interrupted move leaves a retryable state.
3. Which evidence can identify the original document when a legacy reconcile path has been reused or matches both active and archived candidates? Define the diagnostic when identity cannot be established. Test an explicit ID against a conflicting path.
4. How should the move discover and repair incoming links and links from a bundle to files elsewhere in the repository, including `../../../../packages/...`? A concrete source link occurs at `docs/designs/delivery/DESIGN-proposal-handoff/design.md:27`. Distinguish links tooling can repair from those that require review.
5. Can the roadmap migration ship and roll back independently after the logical-path contract lands? Compare a final migration wave in this spec with a separately verifiable proposal. Keep both outcomes within the agreed archive design.
6. What evidence permits an explicit purge of an unimplemented planned document or a same-prefix replacement that absorbs an old ID as an alias? Check active dependencies, rule slugs and citations in both accepted and superseded ADRs. Define how to prove each still resolves to the intended clause, or how its historical source is preserved, before allowing deletion.

## 3. Proposed Design & Impact

**Path and identity.** Put retired `CAP`, `UC`, `UX`, `ARCH`, `DESIGN`, `DOMAIN` and `OPS` documents under `<docs-root>/_archive/<kind>/<original remainder>` by default. Keep the seven original kind directories and every area, bundle and filename below them. Use `docs/_archive/` for global files and `docs/packages/<name>/_archive/` for a registered namespace. Determine namespace membership from the physical docs root (`docs/capabilities/documents/CAP-DOCS-namespaces.md:20`). For layout checks, strip only the `_archive/` immediately inside that root. Read files, return resolved paths and open viewer blobs at their physical locations.

**Index and governance.** Keep archived IDs and aliases in the same repository-wide index. Preserve incoming references and `#rule` resolution, including historical ADR citations. Apply existing status-based visibility in list and search. The index walks docs recursively (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:137`), while the governance checks select category directories (`packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py:397` and `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py:331`). Explicitly scan the archive at every supported docs root in both `RULE-id-convention` and `RULE-spec-format`. Use the logical path for kind, area, bundle and entrypoint eligibility. Exercise namespace mapping and entrypoint eligibility at `packages/devkit-docs/src/devkit_docs/features/documents/services/namespaces.py:109` and `packages/devkit-docs/src/devkit_docs/features/governance/services/entrypoint_paths.py:27`. A malformed archived document must produce the same applicable finding as its in-place counterpart under the same targeting and history policy.

**Moves and support.** Move each `DESIGN-<slug>/` bundle intact. Move a DOMAIN or OPS document with its adjacent `<ROLE-ID>/artifacts/` subtree (`docs/capabilities/documents/CAP-DOCS-document-model.md:278`). Preserve support ownership, relative links within the bundle and the destinations of links crossing its boundary. Check repaired Markdown links with `RULE-markdown-link` (`packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/rule.py:122`). A destination collision must stop the move without overwriting files or leaving a partially moved bundle.

**Spec compatibility.** Preserve `reconcile.md`'s `file` as the historical path used to verify a change (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py:141`). New entries may also record an `id` for an ID-bearing target. Teach `entrypoints derive` to resolve archived targets for both record forms. Its current lookup uses the normalized path (`packages/devkit-spec/src/devkit_spec/features/entrypoints/services/derive.py:85`). Verify a completed bundle with an unambiguous legacy path yields the same document and entrypoint after the move, without rewriting completed bundles.

**Viewer.** Apply the logical path in `localDocsPath`, `bookGroup`, `isArtifactPath`, `formalArea` and `supportRoot` when classifying a document. Use the physical path to open the anchor and its support files (`packages/devkit-viewer/frontend/src/api/identity.ts:13` and `packages/devkit-viewer/frontend/src/api/documents.ts:341`). Verify Book grouping, area, namespace, history filtering and ID navigation at global and package roots. A supporting Markdown file must remain attached to its parent.

**Roadmap migration.** Place `done` and `dropped` milestones at `<docs-root>/_archive/roadmap/MS-<slug>.md`. Keep `planned` and `active` milestones at `<docs-root>/roadmap/MS-<slug>.md`. Migrate the ten tracked global files from `docs/roadmap/_archive/` (baseline `1b4b571e475ee34ddfd2ba67148607b65f206fb7`, count with `git ls-files 'docs/roadmap/_archive/MS-*.md' | wc -l`). Preserve each filename, ID, aliases, status, dependencies and completion assertions. Update both roadmap readers (`packages/devkit-viewer/src/devkit_viewer/features/browse/repositories/worktree.py:190` and `packages/devkit-viewer/frontend/src/api/milestones.ts:35`). Update placement checks and the Backlog close/drop/reopen instructions (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja:80` and `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md:27`). Cover both roots in tests for history enumeration, dependency resolution, placement and reopening. Supersede only the archive-placement clauses of `ADR-roadmap-and-milestones-ledger` (`docs/decisions/2026-11/20261102-roadmap-and-milestones-ledger.md:208`) and `ADR-namespace-milestone-roots` (`docs/decisions/2026-11/20261104-namespace-milestone-roots.md:58`).

**Size and sequence.** Estimate `L` for three dependent waves under the Backlog rubric (`.agents/skills/spec/references/backlog.md:18`). First verify the shared path and identity cases at both roots. Then implement and verify governance and move handling, reconcile compatibility, and the Python and TypeScript viewer readers as independent implementation bundles against that contract. Finally run the content-preserving milestone migration with the updated procedures and verify the migrated checkout end to end. High Planning effort covers the identity and split decisions. High Development effort covers coordinated readers, migration safety and verification.

**Scope Excluded.** Automatic deletion during hygiene, bulk edits to completed spec bundles, and lifecycle changes for ADRs, proposals, feedback or materials are outside this feature. Permanent deletion remains an explicit exception subject to the evidence in question 6. This proposal does not authorize a repository-wide purge.

## 4. Lifecycle & Retirement Criteria

Advance to acceptance after Planning settles the open decisions, records the placement change and demonstrates a safe migration order. Hand the accepted proposal to Development through the proposal workflow. If rejected, retire the draft through Backlog and retain the rejection rationale when it represents a lasting decision (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md:109`).

Delivery is complete when active kind directories exclude moved files, archived documents resolve to their physical paths, and governance fixtures expose errors under both archive roots. Verify a legacy reconcile target, an archived design with support, a citation to a capability rule, a destination collision, and the migrated milestone set on the same checkout.
