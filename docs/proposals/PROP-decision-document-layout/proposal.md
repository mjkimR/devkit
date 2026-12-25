---
id: PROP-decision-document-layout
title: Find project and package decisions by subject
summary: "Choose and implement a folder layout and a single way to find protected choices across project and package documents. Keep each decision with its owner as features and areas change."
status: reviewing
created_at: 2026-12-25
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
boundaries:
  owns:
    - docs/
    - packages/devkit-docs/
    - packages/devkit-dist/
    - packages/devkit-development/
    - extensions/devkit-viewer/
  excludes:
    - specs/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-document-layout] Find project and package decisions by subject

## 1. Background & Hypothesis

A maintainer changing delegation needs to find which choices the team protects, even when several
features use the same rule. A package author also needs to tell whether a choice applies outside that
package. Neither question starts with a document kind or the date of a decision.

The steering directories hold ID-free background, including the glossary and UX object register
(`CAP-DOCS-document-model#steering-documents`). Context selection mirrors the project directory in the
selected package (`packages/devkit-docs/src/devkit_docs/features/documents/services/context_documents.py:37-46`).
Search also reads glossary synonyms by path
(`packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py:40,232`).

`PROP-invariant-documents` lines 73–84 settle a different question. A capability describes a feature.
An invariant document owns all behavior rules of a subject. Several capabilities can follow the same
invariant document and each can follow several. Its accepted home is `<docs-root>/invariants/<area>/`
beside capabilities. Treat that as an accepted design constraint, with no assumption about deployment.

**Hypothesis.** A stable home for each subject and a single index across document kinds let a person
find the decisions that constrain a feature without knowing who may change each rule. An agent can then
read just the applicable sources. A second consumer should require only a link to the shared subject.

## 2. Technical Spike Questions

- **Q1.** Can a reader starting from a feature, an area or a package find the same protected choices?
  How many files and how much text does an agent read before it can answer?
- **Q2.** Which subject owns a choice shared across areas? If a package adopts a project rule, how
  does a reader distinguish its local additions from the shared rule without copying either?
- **Q3.** Can existing references supply a complete index? How does it flag an unresolved owner,
  distinguish a protected clause from an adjacent discretionary rule and avoid stale summaries?
- **Q4.** Which path assumptions in context selection, search, templates, checks and readers must
  change together to preserve lookup and package scope?

## 3. Proposed Design & Impact

Compare two layouts under both `docs/` and `docs/packages/<name>/`. Rank them on long-term use alone.
Exclude one-time migration cost from the ranking.

- Group direction by kind in `direction/steering/` and `direction/intents/<area>/`. Keep the glossary,
  synonyms and UX object register apart in a background directory. Link across kinds by subject.
- Group direction by subject in `direction/<area>/<subject>/`, with applicable Steering and Intent
  records alongside each other. Link shared records from other subjects. Give cross-cutting project
  values a stable home even when the first feature that uses them disappears.

Keep invariant documents and capabilities in their accepted locations in both trials. Test a shared
subject with two consumers, a feature following two subjects and a package with a local choice.
Add another consumer and move one feature between areas. Record missed owners, wrong scope, duplicate
statements, files opened and words read. Reject any layout that loses a choice or changes its scope.
Prefer the layout with lower reading cost when both return the complete set.

Implement the selected layout and one human-facing index or query by area and subject. Starting from
either a capability or an invariant document, show the protected choices, scope and links to the
owning passages. Keep rules of different authority together. Derive navigation from the owners and
their links so the index never becomes a second place to edit decisions.

## 4. Lifecycle & Retirement Criteria

Deliver placement guidance, discovery and checks for both roots. Move affected live documents with their
support files and repair incoming and outgoing links, including fragments. Verify the same IDs, aliases,
package selection, glossary expansion and resolved targets before and after the move. Exercise a collision
and a broken link. Retain the old layout until each move has a verified destination and a rollback path.

**Non-goals.** Leave the formal meaning and format of Intent open to its own proposal. Layout trials can
use representative text. Preserve the accepted invariant design, ADR chronology and historical snapshots.
Exclude a dedicated viewer screen and any requirement to load the whole index into every agent context.
