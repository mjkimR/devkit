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

**Hypothesis.** Stable owners and one scoped lookup across document kinds let a person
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

Keep direction by kind, with area directories inside each area-specific kind (B).
The user preferred this convention over one folder per subject (A) for extensibility
and stability. Withdraw the earlier PADR named “Group direction by subject at each docs
root” (slug `direction-by-subject`) because it selected A. `PADR-direction-by-kind`
records the replacement. Both can share a single value by link. A gathers one subject
for manual browsing. B lets an author add another Intent in the same area without
putting the shared value under either Intent.

Reconsidering the whole tree in `MAT-decision-tree-options` still favors B.
Permanent subject addresses avoid moves on area reassignment, but the area boundaries
used for scoped work would need to be derived. Grouping by purpose reduces root breadth
while adding a level to common paths. Keep direct kind and area prefixes. Exclude migration
cost from this comparison. Keep migration checks in section 4.

The Host selected an on-demand query. With equal passage costs, it avoids regenerating
a tracked Markdown index after edits. Return structured results the Viewer can reuse
to bring one subject together across kinds. No additional screen is required.
Reserve `background/` for descriptive files so Steering has one meaning.

Use the same layout for eligible kinds under `docs/` and each registered package root.

```text
docs/
  background/{glossary.md,glossary.yaml,ux-objects.md}
  direction/steering/cost.md
  direction/steering/delivery/delegation.md
  direction/intents/delivery/{coordinator.md,review.md}
  invariants/delivery/INV-writing.md
  capabilities/delivery/CAP-DLV-adaptive-development.md
  capabilities/distribution/CAP-DIST-essential-bundle.md
  decisions/2026-12/...
  packages/mobile/
    background/glossary.md
    direction/steering/delegation.md
    capabilities/mobile/...
    invariants/mobile/...
```

These examples illustrate placement. Create a file only for content its author owns.
Both Intents can link to the cost principle. Splitting review into two trade-offs changes
only the affected Intent and its links. Changing a consumer's area leaves shared direction
in place. Transfer an area-specific record only when its own area changes. Preserve its
key and repair path references. Review applicability when the last consumer leaves.
A project value remains until its owner retires it.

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
5. Compare the reverse view with a separately prepared list of expected consumers. Remove
   one valid adoption entirely. Require the comparison to flag the missing consumer even
   when every remaining link resolves. Split retries out of delegation and verify that
   unrelated handoff links still resolve to the same owner.

**Non-goals.** No authority policy, Intent schema, adoption of a new delegation rule, dedicated
Viewer screen, wider tree migration, mandatory catalogue in agent context, new feature dependency, or change to ADR
chronology, invariant placement or historical snapshots.
