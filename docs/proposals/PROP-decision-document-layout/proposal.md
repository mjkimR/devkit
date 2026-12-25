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
    - scripts/handbook.py
    - tools/devkit-dev/tests/integration/test_handbook_script.py
    - bundles/devkit-catalog/src/devkit_catalog/app_uiux_improve/
    - bundles/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py
    - guides/bundles/app-uiux-improve.md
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

`MAT-decision-layout-trials` compares two concrete trees using current delegation clauses and
an illustrative package. `MAT-decision-document-layout-moonshot` records the independent alternative.

| Question | Result |
| --- | --- |
| Q1. Can a reader find the same choices? | Both layouts reach the same passages given the same links. The explicit handoff example costs 163 words across three files. The mobile addition raises this to 172 words across four. |
| Q2. Who owns shared choices? | Group by the outcome that changes together. A feature adopts the subject. A local addition links to the global choice and stays in the package. |
| Q3. Do existing links suffice? | No. One rule has no outgoing references. Incoming citations include superseded decisions. Keep adoption distinct from mention and expose gaps at clause level. |
| Q4. What moves together? | Background, context declarations, search, seed files, checks, authoring tools and downstream readers. The blueprint lists the affected owners and verification. |

## 3. Proposed Design & Impact

### Planning decisions

The reading costs tie. The browsing preference remains open. Prefer **subject folders** for the question “what governs delegation?” A person can inspect the two direction files in one directory. Grouping by kind puts
all values together for a project-wide audit but requires switching directories for this task.
Keeping the old `steering/` name for background would give a reader looking for Steering two
plausible destinations. Choose `background/` so each name has one meaning. The comparison
excludes migration cost.

A generated Markdown index would support browsing directly in a repository. Prefer a query for
fresh passage links without regenerating a tracked page after each edit. This entry choice remains open.

Use the same structure under `docs/` and a registered `docs/packages/<name>/`. The following tree illustrates both scopes.

```text
docs/
  background/{glossary.md,glossary.yaml,ux-objects.md}
  direction/shared/cost/steering.md
  direction/delivery/delegation/{steering.md,intent.md}
  invariants/delivery/INV-writing.md
  capabilities/delivery/CAP-DLV-adaptive-development.md
  capabilities/distribution/CAP-DIST-essential-bundle.md
  decisions/2026-12/...
  packages/mobile/
    background/glossary.md
    direction/delivery/delegation/steering.md
    capabilities/mobile/...
    invariants/mobile/...
```

The direction and invariant examples are illustrative. Create a file only for content its author owns.
Use a stable owning area, with `shared` for a value independent of any one area. A feature move
changes its area membership alone. Move a subject only when its ownership changes. Keep the subject
key stable across that move. Removing the last consumer triggers a review of continuing applicability.
It never deletes a project value automatically.

### One lookup

Extend `devkit docs` with one read-only choice query over the existing document index and scoped
direction files. For example, `uv run devkit docs choices --subject delegation --namespace mobile`
would show global choices under each applicable feature and the separate mobile addition below its
parent. A capability seed follows its own links and all subjects it adopts. An invariant seed
returns the subject's own choices, with links to consumers for context. Reverse links cannot import
unrelated choices of those consumers.

Give each result a source scope, applicable scope, subject, owner ID or scoped file, passage range,
and link back to the source. Show the exact protected passage on request. Resolve aliases before
deduplicating and retain distinct applicability. Use the owner’s evidence of protection. A rule,
folder, keyword or ADR link alone cannot classify an adjacent clause. Flag missing evidence,
ambiguous targets and conflicting local choices at their source. A query can account for declared
links only. A reviewer checks omissions against known examples.

Keep interface commitments with their capability and behavior with its current owner. Read the
capability while it owns the rule, then the invariant once transferred. Use one source at a time.
`PROP-invariant-documents` is accepted at the evidence revision with no matching Development branch.
This design works in either order. `PROP-human-decision-authority` determines how to judge protection.
`PROP-feature-intent` owns optional Intent semantics. `PROP-decision-context` owns task-specific
delivery. Coordinate these contracts before implementing a reader that depends on them.

## 4. Lifecycle & Retirement Criteria

1. Inventory each registered root and its incoming and outgoing links, support files, fragments,
   canonical IDs, aliases, search expansions and context selection. Capture the baseline before
   changing the same checkout. Preserve the original tree until every destination has been checked.
2. Exercise each move on a copy in Development tests. Stop before writing on destination collisions,
   ambiguous ownership, a missing target or a broken fragment. Never overwrite project content.
3. Switch readers and live sources together. Verify the same intended destinations and scope after
   relocation. Preserve historical snapshots and handbook reads at pinned commits. On failure restore
   the pre-move sources, links and readers together from the recorded baseline.
4. Repeat the trial with a third consumer and a feature area change. Require every expected passage
   once per applicability, zero scope leaks, and visible gaps on each injected fault. Compare the
   words returned with the same fixture inputs and record every excess passage. Inspect the manual
   route from both roots.

**Non-goals.** No authority policy, Intent schema, adoption of a new delegation rule, dedicated
viewer screen, mandatory catalogue in agent context, new feature dependency, or change to ADR
chronology, invariant placement or historical snapshots.
