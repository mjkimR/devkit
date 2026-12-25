---
id: DOMAIN-delivery-relationships
title: "Delivery relationships"
status: active
area: delivery
summary: "Distinguishes proposal and spec identity, milestone membership, Unit prerequisites and provenance from task identity and dependencies within one spec."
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
| Milestone membership | Answers which milestone groups this proposed work: a proposal's `milestone` names an MS anchor. SPEC milestone metadata supplies no membership reference. | `CAP-DOCS-document-model` §3.3 owns the grammar. |
| Unit prerequisite | Answers which other Unit this Unit depends on: `depends_on` on a proposal/spec anchor names exact PROP/SPEC anchors. Milestone dependencies form a separate MS graph. | `CAP-DOCS-document-model` §3.3 owns both grammars. |
| Provenance | Answers where this Unit originated: `proposal`, `decomposed_from` and Unit `supersedes` preserve origin outside the current reference graph; `refs` does not expose them as current references. | `CAP-DOCS-document-model` §3.3 owns their interpretation. |
| Task identity | The enclosing spec and inline task ID together identify a task. The checklist ordinal identifies its position for retained scope-extension evidence. | `CAP-DLV-spec-bundles` §4 |
| Task dependency | A task's `_Depends-On:` names prerequisite task IDs in earlier waves of the same spec. The containing Unit's prerequisites belong to its anchor. | `CAP-DLV-spec-bundles` §4 |

At handoff, outgoing Unit prerequisites are carried to the spec and live incoming prerequisite targets are relocated.
Milestone membership is not carried. The retained `proposal` field records origin, not a current prerequisite or
fulfillment claim. These transformations and their refusal behavior belong to `CAP-DLV-proposal-handoff` §4.1.

### A request across attempts

A neutral request has an identity before a delivery task exists. One pickup connects a task to its request.
A pause preserves both. A return keeps the attempt and creates a successor with a new ID.
For example, an import request in Spring becomes an Adaptive workspace. Its pickup evidence retains Spring,
but membership ends. On return, the queued remainder rejoins Spring if still valid and takes the incoming edge
from the reporting feature under user authority. The earlier attempt cannot satisfy that edge.
`CAP-DLV-proposal-handoff` owns the transition and `CAP-DLV-backlog-and-milestones` owns readiness.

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

## Update triggers

Recheck the return example when `returned_from`, `returned_to`, placement or pickup proof changes.

- `CAP-DOCS-document-model` §3.3 changes a relationship field or its graph.
- `CAP-DLV-proposal-handoff` §4.1 changes how handoff carries, relocates or drops a relationship.
- `CAP-DLV-spec-bundles#optional-fields` changes how a spec starts without a proposal.
- `CAP-DLV-spec-bundles` §4 changes the scope of a task ID, its dependency order or the use of its checklist ordinal.
