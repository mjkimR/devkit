---
id: DOMAIN-delivery-relationships
title: "Delivery relationships"
status: active
area: delivery
summary: "Distinguishes proposal and spec identity, milestone membership, Unit prerequisites and provenance from checklist dependencies, delivery task identity and optional assignment bindings."
related_capabilities: [CAP-DOCS-document-model, CAP-DLV-proposal-handoff, CAP-DLV-spec-bundles]
---

# [DOMAIN-delivery-relationships] Delivery relationships

When work moves into Development, readers confuse proposal/spec identity, milestone membership, prerequisite and
provenance: each answers a different question, and handoff carries, relocates or drops each differently.

## Relationship overview

In SDD a proposal and a spec are different Unit anchors: Planning settles a proposal's direction; handoff creates the spec
bundle for Development. `CAP-DLV-proposal-handoff` §4.1 owns that transformation and its validation.
A direct spec starts without a proposal or milestone membership (`CAP-DLV-spec-bundles#optional-fields`).

In SDD the anchor identifies the Unit. A checklist task ID identifies work within its enclosing spec.

| Concept or relationship | Distinction | Authoritative owner |
| --- | --- | --- |
| Milestone membership | Answers which milestone groups this proposed work: a milestone's `proposals` list names proposal anchors. A spec has no membership. | `CAP-DOCS-document-model` §3.3 owns the grammar. |
| Unit prerequisite | Answers which other Unit this Unit depends on: `depends_on` on a proposal/spec anchor names exact PROP/SPEC anchors. Milestone dependencies form a separate MS graph. | `CAP-DOCS-document-model` §3.3 owns both grammars. |
| Provenance | Answers where this Unit originated: `proposal`, `decomposed_from` and Unit `supersedes` preserve origin outside the current reference graph; `refs` does not expose them as current references. | `CAP-DOCS-document-model` §3.3 owns their interpretation. |
| Delivery task | The active request keeps its original task ID, approach and origin across delegation, including work without a Unit. | `CAP-DIST-sync-and-transactions#task-continuity` |
| Assignment binding | A stable assignment key belongs to one task and project. A caller serves the assignment for one binding generation. | `CAP-DIST-working-context#binding` |
| Note revision | A checkpoint or a Host correction advances the revision within one generation. It conveys no workflow progress or ownership. | `CAP-DIST-working-context#scoped-update`, `CAP-DIST-working-context#corrected-brief` |
| Checklist task identity | The enclosing spec and inline task ID together identify a task. The checklist ordinal identifies its position for retained scope-extension evidence. | `CAP-DLV-spec-bundles` §4 |
| Task dependency | A task's `_Depends-On:` names prerequisite task IDs in earlier waves of the same spec. The containing Unit's prerequisites belong to its anchor. | `CAP-DLV-spec-bundles` §4 |

At handoff, outgoing Unit prerequisites are carried to the spec and live incoming prerequisite targets are relocated.
Milestone membership is not carried. The retained `proposal` field records origin, not a current prerequisite or
fulfillment claim. These transformations and their refusal behavior belong to `CAP-DLV-proposal-handoff` §4.1.

### A request across attempts

A neutral request has an identity before a delivery task exists. One pickup connects a task to its request, and a
return leaves two identities: the ended attempt and its successor.
For example, an import request in Spring becomes an Adaptive workspace. Spring drops the proposal ID.
The roadmap at the pickup source commit shows where the request belonged. On return, if the placement still holds,
Spring lists the queued successor. The reporting feature waits for that successor. `INV-request-ownership` owns these transitions.

## Membership-change walkthrough

Suppose proposal A belongs to milestone Spring and depends on spec Foundation.
Moving A's membership to milestone Summer changes the grouping relationship. That move alone says nothing about
whether Foundation is complete or whether A still depends on it. It creates no proposal/spec origin relationship.

If A is then handed off, the resulting spec retains the prerequisite and the proposal origin, while milestone
membership stays outside the spec. The projected dependency validation and reference relocation follow
`CAP-DLV-proposal-handoff` §4.1.

## Two specs with the same task ID

Suppose an importer spec depends on a catalog Unit and an exporter spec depends on a storage Unit. Each spec calls
its first-wave interface task `T-01`. When the importer's second-wave parser lists `_Depends-On: T-01_`, it
requires the importer's interface. Completing the exporter's `T-01` satisfies neither that parser dependency nor
either spec's Unit prerequisite.

## Two delegates on one task

For task `build-7`, the resolver returns `sdd` with origin `default` to the Host, parser writer
and reviewer. Their assignment keys are `host`, `parser` and `review`. The parser writer's first
checkpoint changes only the parser receipt from generation A, revision 0 to A, revision 1.
The binding Host corrects the parser brief to request a check of empty input first. The parser
moves to A, revision 2. Its scope and permissions stay the same. The reviewer sees no change.
After the writer stops, the Host replaces it with the same role, scope and corrected brief. The replacement receives generation B, revision 0
for `parser`. The old receipt can no longer update it. The other two generations and the Unit stay
unchanged. The same thread ID alone would establish none of those relationships.

The same Host can also bind `navigation` and `search` for `build-7`. Inspecting `search` leaves
the next checkpoint addressed to `navigation` when the Host supplies that key and version.
After preserving search findings in the parent, the Host retires that assignment. Reusing its
name gives no continuity of generation. A second task can have its own `search` even while both
investigations run. The task ID distinguishes the two details.

## Update triggers

Recheck the delegate example when `CAP-DIST-working-context` changes assignment keys, callers,
generations or revisions, or the resolver changes task identity.

Recheck the return example when `returned_from`, `returned_to`, placement or pickup proof changes.

- `CAP-DOCS-document-model` §3.3 changes a relationship field or its graph.
- `CAP-DLV-proposal-handoff` §4.1 changes how handoff carries, relocates or drops a relationship.
- `CAP-DLV-spec-bundles#optional-fields` changes how a spec starts without a proposal.
- `CAP-DLV-spec-bundles` §4 changes the scope of a task ID, its dependency order or the use of its checklist ordinal.
