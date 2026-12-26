# Unreviewed working notes for decomposition

Historical design candidate only. The owner selected the split, leaving the design to each child.

````markdown
---
id: PROP-steering-and-intent-hierarchy
title: "Read project Steering before design choices and trace applicable Intent"
summary: "Give designers the project's goals before they compare options. Let them find every applicable Intent for a feature and trace the purposes behind it without duplicating files."
status: reviewing
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-human-decisions
size: L
boundaries:
  owns:
    - docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    - docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/behavior/usecases/documents/UC-find-the-right-documents.md
    - docs/behavior/usecases/delivery/UC-advance-an-idea.md
    - docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/system/designs/documents/DESIGN-choice-identity/design.md
    - docs/system/domain/
    - docs/reference/development/reference/docs.md
    - docs/reference/development/reference/adaptive.md
    - docs/reference/development/reference/spec.md
    - docs/reference/background/glossary.md
    - docs/direction/intents/delivery/adaptive-delegation.md
    - docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md
    - docs/decisions/records/2026-12/20261226-decision-context.md
    - docs/decisions/records/2026-12/20261225-purpose-grouped-docs.md
    - packages/devkit-docs/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
    - packages/devkit-development/README.md
  excludes:
    - packages/devkit-dist/
    - libs/
    - extensions/
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-steering-and-intent-hierarchy] Read project Steering before design choices and trace applicable Intent

**Purpose.** People choosing a design can read the project’s direction before framing options, find every applicable trade-off and trace the wider goals it serves. Routine work stays lightweight and a broader purpose does not extend a decision’s authority.

## 1. Background & Hypothesis

An agent can shortlist designs before it knows a project goal exists. A feature owner can adopt a
trade-off yet omit a second one that applies to the same files. Finding an ancestor by citation alone
does not tell the reader whether it supplies a binding decision, evidence or a wider purpose.

The original request and rationale remain in `materials/pickup.yaml`. The two changes below serve one
decision, choosing a design in light of project direction and the commitments that actually cover it.
Verify each independently. The goal agrees with `MS-human-decisions`.

## 2. Technical Spike Questions

The deterministic examples in `materials/20261226-steering-and-intent-hierarchy-spike.md` compare
reading costs, path matches, source moves and graph support. The alternative designer's comparison
is in `materials/20261226-steering-and-intent-hierarchy-moonshot.md`.

- **What does reading everything cost?** Two one-line goals add two reads and 82 UTF-8 bytes to the
  example delegated outcome. A routine fix adds zero. The checkout itself has only background.
  Neither measurement justifies a cap or predicts agent performance.
- **Can an owner link replace a path selector?** Only a known adoption survives before paths are known.
  Paths find overlap across features without replicating that declaration in every consumer.
  Preserve both reasons and separate unknown facts from confirmed matches.
- **Is a graph engine necessary?** A five-edge purpose chain exceeds one Cypher query. Projecting
  additional content nodes saves no author edits in the move comparison. Use the ordinary choice reader
  for the complete audit. Leave the optional graph and its three-hop ceiling unchanged.

## 3. Proposed Design & Impact

### Read project Steering before design

`PADR-steering-before-design` proposes a single authoring home for project direction.
Read every direct Markdown topic under `docs/direction/steering/` in full, in path order.
An example is “Keep checkout usable with a keyboard.” A goal can cite a trade-off. Free-form goals,
principles and non-goals need no declaration. Recording a governing priority still requires the
decision maker, scope, precedence and limits in `CAP-DOCS-documentation-ownership#steering-values`.

The agent framing options reads the collection at the start of SDD Planning and before a direction
choice in direct specification or Development. In Adaptive, read it after identifying a delegated
outcome, before defining success or choosing the first experiment. For a specified action wait until
design judgment first arises. Read again before a changed direction if necessary. The narrow timing
exception to `ADR-adaptive-host-discretion` §4 awaits the owner's decision. The recommendation leaves
general discovery, orchestration, reviews and all other sequencing to the Host.

List the directory at the trigger, without adding bodies to `get-context docs`. Reuse unchanged
readings in the same context. Check membership and file revisions again at each trigger, discard
removed topics and read changed or added files. After context loss read the current set in full.
A missing directory is empty. Report inaccessible or invalid sources and hold only the design
choice that could depend on them. Continue independent work. Keep early evidence gathering,
brief-only alternative design and execution of settled changes free of blanket reads.

### Preserve scoped sources

Only project-wide topics enter the automatic set. Keep `reference/background/`, its glossary,
style references, registers, package selection through `--for` and existing background limits intact.
Do not apply their caps to direction. Preserve the reader for grouped project-area and package
Steering, including package areas. Inspect applicable local values during scoped decision discovery,
including undeclared priorities in the affected area or package. Local sources retain their grant.
Use the flat root for new project-wide topics and Intent for recurring trade-offs.

Migrate only by explicit owner action. Inventory qualified keys, source passages, status, Basis,
incoming `Applies`, `Refines` and ordinary links first. A genuinely shared project topic may move
from an area to the root with the same key after checking collisions and repairing physical links.
Leave scoped values in place. Converting a sourced trade-off to Intent requires repairing all
consumers and evidence in the same change, then comparing old and new results per application.
Keep the original until a unique mapping and equivalent scope are verified. No automatic promotion,
deletion, overwriting or revival of ungrouped paths.

### Collect choices independently of the purposes they serve

`PADR-intent-coverage-and-purpose` retains `DESIGN-choice-identity`. Add optional `paths` to the
single subject's frontmatter. Keep `Scope` in the declaration. For example, the following excerpts
belong to `shop/intent/cart`. Keep the existing sections and cite the decision supporting each link.

```markdown
---
title: Show the final amount
summary: Read when displaying the amount due in the cart.
paths:
  - "packages/shop/src/cart/**"
  - "packages/shop/tests/cart/**"
---

Subject: prices
Scope: adaptive

## Purpose

Advances: global/intent/accessible-checkout
Advances: shop/intent/clear-prices
```

Use an anchored, case-sensitive workspace-relative pattern. `*` and `?` stay within one segment.
A whole `**` segment matches zero or more segments. Use positive patterns only. Reject leading
slashes, drive prefixes, traversal, empty segments, escapes, classes, braces and negation.
Match literal file inputs lexically, including a planned file. Never walk the filesystem to expand them.

Start with `devkit docs choices --owner <feature> --namespace shop`, then compare subject, area
and package declarations. Before paths are known, an applicable `Applies` link still works.
Check relevant summaries and Situation even for records with no consumer. A path-only candidate
remains pending until a path is known or independent evidence settles it. Do not treat a missing
path as either a positive or a negative. Recheck as the work becomes concrete.

For one Adaptive application, add `--mode adaptive --path packages/shop/src/cart/total.py --explain`.
Combine existing feature adoptions and matching declarations. Group each input by its registered
package, using global for unowned files. A global pattern may span packages. A local pattern stays
within its package. Keep only compatible modes and verify Situation, Basis, exceptions and authority
before acting. Do not infer a human priority from a match. A path alone cannot establish the
specific adoption needed by a package refinement.

An `Advances` line links the whole child record to a broader record. Show the route from each
selected passage through its owning record. A specific passage can express only part of that record.
Never attribute the linked parent's priority to that passage. Require a source for the wider purpose.
Ordinary citations, matching paths, `Refines` and adoption create no purpose edge.

## Non-Goals

No new workflow stage, approval, permanent index, authoring quota, broad context load, mandatory
Cypher dependency, graph schema change, viewer surface, automatic migration or live agent experiment.
Keep `devkit docs list --file` literal. Do not change explicit orchestration, Adaptive steering
controls or general method selection.

## 4. Lifecycle & Retirement Criteria

Keep both checks independently repeatable. Retain the existing readers while supported scoped sources
exist. Any future retirement requires a separate compatibility decision and verified migration.
Close the work after both scenario groups pass against source fixtures and the updated instructions.
The Planning turn records no acceptance or handoff.

## Acceptance Criteria

### [AC-01] Give direction setters the project goals

Read `ADR-steering-documents` §4, `ADR-purpose-grouped-docs` §4 and the original request in
`materials/pickup.yaml`. Trace SDD Planning, direct specification and a reopened Development decision
against two topics and an unrelated glossary. Verify both complete topics precede the first option.
Replay unchanged, edited, removed, unreadable and lost-context cases. Expect no redundant body reads,
one changed topic refreshed, withdrawn content discarded and the gap named. A settled task, early
Scout and execution-only worker incur no extra full read. Keep the loading mechanism open.
Verify `ADR-direct-scout-discovery` §4 and `CAP-DLV-proposal-planning#moonshot-brief` on those briefs.

### [AC-02] Limit the Adaptive exception

Read `ADR-adaptive-host-discretion` §4, `ADR-decision-context` §4 and
`global/intent/adaptive-delegation` before editing. Subject to the explicit timing decision, replay
the outcome, routine fix and fix that reveals a public behavior choice. Check that full reading precedes
success criteria or experimentation for the outcome and first comparison for the expanded fix.
Compare full reads and bytes against identical inputs with the trigger disabled. Accept the added
design read only. Verify the routine fix remains direct, with no new evidence record, review,
delegation limit or gate. Confirm the Host can still choose different methods for identical work.

### [AC-03] Keep existing owners and sources

Read `ADR-namespace-steering-directories` §4, `ADR-namespace-steering-registers` §4,
`ADR-grouped-docs-only` §4 and `ADR-human-decision-authority` §4. Exercise root, area, package
and package-area values alongside matching and unrelated background. Check context summaries,
package selection, passage owners, status, line evidence and package grants before and after a
same-key area move. A collision leaves both files untouched. An earlier ungrouped prefix still
blocks dependent writes. Accept manual migration effort to keep evidence and protect local discretion.

### [AC-04] Find every declared contribution

Read `CAP-DOCS-document-model#scoped-adoption`, `CAP-DOCS-document-lookup#choice-selection`,
`DESIGN-choice-identity` and `ADR-intent-records` §4. Verify the spike's cart gets base, shop and
cart, while stock gets base and shop. Add the cross-package pattern and a second file. Keep all
reasons once per application, distinguish source roots, reject incompatible modes, and separate
applications across packages. Check malformed patterns, no glob, owner plus paths, subject or package
before files, stale sources and pagination. Confirm existing invocations and literal file rejection
stay identical. Accept checking Situation manually where declarations cannot establish facts.

### [AC-05] Protect authority despite overlap

Read `ADR-human-decision-authority` §4 and `CAP-DOCS-document-lookup#partial-selection`.
Test an exact project adoption with delegated package discretion, a sibling-only adoption, an
incompatible mode, missing Basis, a planned premise and conflicting protections. Keep valid project
passages, report gaps, distinguish proposed direction and preserve current commitments. A specific
match cannot remove a protected freedom. Escalate only unresolved effects outside discretion.
Inspect decisions by direct progressive lookup per `ADR-direct-scout-discovery` §4.

### [AC-06] Trace a purpose without granting it

Read `ADR-document-graph-projection` §4 and `CAP-DOCS-document-lookup#cypher-depth`.
With the optional engine absent, replay the spike's diamond and five-edge route. Assert seven
unique nodes and seven edges, both routes retained and no ancestor selected by ancestry alone.
Exercise a mere mention, a missing or retired parent, duplicate keys, a self-loop, a longer cycle,
a planned parent and an area move. Keep valid contributions and report incomplete evidence.
Accept maintaining separate authored links. Compare results with the engine installed and verify
the graph still rejects four-hop queries.

````
