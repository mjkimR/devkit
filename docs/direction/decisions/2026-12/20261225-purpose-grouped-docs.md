---
id: ADR-purpose-grouped-docs
title: Group document kinds by purpose at each docs root
summary: For people filing and finding decisions across a project and its packages, we group document kinds by purpose and follow scoped owner links, to keep subject choices discoverable across areas, accepting deeper paths and an explicit upgrade.
proposal: SPEC-purpose-grouped-docs
supersedes: [ADR-steering-documents, ADR-namespace-steering-directories, ADR-namespace-steering-registers, ADR-writing-and-terminology-guidance, ADR-document-system, ADR-ux-screens, ADR-usecases-replace-stories, ADR-dual-source-of-truth-and-periodic-reconciliation, ADR-area-scoped-design-bundles, ADR-formal-role-document-identities, ADR-docs-root-archive-placement, ADR-namespace-milestone-roots, ADR-roadmap-and-milestones-ledger, ADR-viewer-namespace-roadmap-discovery, ADR-proposal-acceptance, ADR-orchestration-workers, ADR-worktrees-and-scope, ADR-feedback-lifecycle-ledger, ADR-discard-rejected-planning, ADR-adaptive-development-and-research]
status: accepted
created_at: 2026-12-25
---

# [ADR-purpose-grouped-docs] Group document kinds by purpose at each docs root

Superseded in part by `ADR-grouped-docs-only`: the clause retaining the installed layout of each root until explicit migration.

Superseded in part by `ADR-adr-material-locations`: the assignment of decision records and materials to one purpose group.

## 1. Context & Problem Statement

Participation in one feature can depend on a value, a trade-off and a subject rule
maintained by different owners. A single directory cannot collect every such combination.
The term Steering also covers a glossary in the installed layout. A person choosing where
to file a commitment needs a distinction that stays useful as kinds and areas grow.

## 2. Decision Drivers

- Give each purpose a stable entry point while retaining kind and area as work boundaries.
- Preserve one owner for each statement and make adoption visible across purposes.
- Keep the cost of browsing and maintaining links visible as the number of kinds grows.
- Protect installed files, live work and evidence when changing a published layout.

## 3. Considered Options

- **Minimal change.** Keep the tree and add a scoped query. The root still mixes purposes
  and Steering retains two meanings.
- **B.** Separate background and direction. Most kinds remain one step away. Each new kind
  expands the top-level choice.
- **Permanent subject folders.** Moves between areas leave paths stable. Every area boundary
  requires a derived list. Shared choices still need scoped links.
- **Grouped D with invariants in direction (selected).** New kinds fit inside six purposes.
  A reader who already knows the kind often opens another directory.

## 4. Decision Outcome

We group by purpose to keep entry points stable and use owner links to answer cross-group
questions. The ranking excludes migration cost. The installation still needs a safe transition.

- Each root places an eligible kind under its purpose, with the existing suffix and owner.
  → `CAP-DOCS-document-model#purpose-groups` (MUST).
- Archived paths mirror the grouped layout.
  → `CAP-DOCS-document-model#archive-placement` (MUST).
- A subject's invariant and adjacent model have a reserved home in direction.
  → `CAP-DOCS-document-model#invariant-reservation` (MUST).
- Background registers remain separate from human values.
  → `CAP-DOCS-document-model#steering-documents` (MUST).
- Scoped passage selection follows the owning statement and its evidence.
  → `CAP-DOCS-document-lookup#choice-selection` (MUST).
- Installed roots retain their own layout through upgrade until explicit migration.
  → `CAP-DOCS-docs-bundle#root-selection` (MUST).

Supersedes in part `ADR-steering-documents`: the project background directory, register paths and context directory declaration.

Supersedes in part `ADR-namespace-steering-directories`: the namespace background path, its provider mirror and background fallback when no namespace is registered.

Supersedes in part `ADR-namespace-steering-registers`: the glossary, synonym and UX register locations at both kinds of root.

Supersedes in part `ADR-writing-and-terminology-guidance`: the project glossary and synonym locations for terminology exceptions.

Supersedes in part `ADR-document-system`: the seeded synonym location and the single directory component assumption for kind placement.

Supersedes in part `ADR-ux-screens`: the area-specific UX location and register paths used for authoring and reflection.

Supersedes in part `ADR-usecases-replace-stories`: the location of use cases under each docs root.

Supersedes in part `ADR-dual-source-of-truth-and-periodic-reconciliation`: the capability and use case paths identifying the specification ledger.

Supersedes in part `ADR-area-scoped-design-bundles`: the design and domain directory prefixes in the Design and Domain clauses.

Supersedes in part `ADR-formal-role-document-identities`: the direct operations directory prefix for flat operations files.

Supersedes in part `ADR-docs-root-archive-placement`: the physical kind and milestone prefixes, allowed archive directory list, logical path predicate, discovery paths and completed reconcile target counterpart mapping.

Supersedes in part `ADR-namespace-milestone-roots`: the active and planned namespace roadmap path and its placement check.

Supersedes in part `ADR-roadmap-and-milestones-ledger`: the remaining direct roadmap directory references in the milestone file, validation and skeleton clauses.

Supersedes in part `ADR-viewer-namespace-roadmap-discovery`: the direct roadmap root prefixes in dashboard and roadmap discovery.

Supersedes in part `ADR-proposal-acceptance`: the proposal anchor, capability area fallback and Planning feedback prefixes.

Supersedes in part `ADR-orchestration-workers`: the proposal paths in attachment checks and the dated materials path in worker scope.

Supersedes in part `ADR-worktrees-and-scope`: the proposal directory prefix for post-finish cleanup.

Supersedes in part `ADR-feedback-lifecycle-ledger`: the materials and capability area paths used in feedback review.

Supersedes in part `ADR-discard-rejected-planning`: the independent materials destination for retained research.

Supersedes in part `ADR-adaptive-development-and-research`: the retained investigation directory prefix.

The reservation corrects only the location in `SPEC-invariant-documents` and
`ADR-invariant-documents` clause 1 and its archive extension. Its accepted reasoning about
one subject, gradual transfer and adjacent support stands. Apply the delivery-order procedure
in the blueprint before implementing either interpretation of that location.

## 5. Consequences

Purpose prefixes preserve local kind boundaries and the flat operations shape. Subject links
need maintenance across moves. The query cannot prove that an undeclared consumer is absent.
A mixed installation can require manual reconciliation. Readers that predate the grouped
layout need upgrading before a switch.

## 6. Confirmation

Compare `MAT-purpose-grouped-trials` with the delivered query and filing guide. Verify
project and package paths, the complete archive round trip, scaffold and register writes,
handoff and recovery against the blueprint. Review only for missing adoptions, the force
of a human decision and the reasoning from its premises.
