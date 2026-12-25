---
id: MAT-decision-tree-options
title: Where to keep decisions as the documentation tree grows
summary: "Compare the current tree, kind-first placement, permanent subject folders and purpose groups using the same ownership changes and passage reads. Separate physical browsing from scoped retrieval."
created_at: 2026-12-25
---

# [MAT-decision-tree-options] Where to keep decisions as the documentation tree grows

**Recommendation.** Keep direct access by kind and put optional direction under its own
branch (B). For subjects that cross areas, expose one read-only view over scoped owner links.
A permanent subject address (C) is strongest for area transfers. A purpose hierarchy (D)
reduces the choices at the root. Neither makes an adoption link redundant.

## Current tree

At `68dcde875140bc309de72988cfdc38b6372ea3b5`, `git ls-tree -r --name-only 68dcde875:docs`
lists 852 tracked files. Group by the first path component. Counts include guides, evidence
and support files. Each directory total includes its entire subtree.

| Responsibility | Existing entries and file counts | What stays together |
| --- | --- | --- |
| Entry and background | `README.md` 1, `steering/` 3 | Glossary, synonyms and UX object register |
| Feature contracts and interaction | `capabilities/` 65, `usecases/` 24, `ux/` 5 | One owner per fact, many links across kinds |
| Structure and meaning | `architecture/` 17, `designs/` 8, `domain/` 4 | System views and assets, design bundles, domain models |
| Operation and usage | `operations/` 4, `development/` 24 | Symptom routing, contributor guides and command reference |
| Decisions and evidence | `decisions/` 190, `materials/` 362 | Dated rationale, dated studies and evaluations |
| Work and history | `roadmap/` 3, `proposals/` 104, `_archive/` 38 | Milestones, proposal bundles and terminal documents with their support |

Read each `usecases/*/UC-*.md` frontmatter list of capabilities. Resolve each ID to
the parent directory of its matching `capabilities/*/CAP-*.md` file. Of 23 use cases,
12 reach one area, four reach two, two reach three and five reach four. For example,
`UC-run-parallel-work-safely` links collaboration, traceability, delivery and worktree.
`UC-read-formal-document` reaches Viewer alone. The counts establish cross-area links.
One decision can also cross boundaries. `ADR-paired-development-installation` traces
delivery, harness and distribution clauses. It keeps one rationale with links to each
owner. These observations measure neither navigation frequency nor the number of future transfers.

## Four ways to organize the tree

**Current layout with minimal additions.** Keep ID-free background in `steering/`.
Use citations in existing documents for direction. This adds no directory, but an ordinary
mention cannot distinguish adoption from explanation. A scoped query could improve this
baseline too. It would still leave the name Steering serving two purposes.

**B, direct access by kind.** Keep every current kind at its depth. Separate background
and add direction. Preserve a flat home for kinds that have no area. A single project
principle can serve several areas.

```text
docs/
  README.md
  background/{glossary.md,glossary.yaml,ux-objects.md}
  direction/steering/{cost.md,delivery/delegation.md}
  direction/intents/delivery/{coordinator.md,review.md}
  {capabilities,invariants,usecases,ux,designs,domain}/<area>/...
  architecture/{ARCH-*.md,assets/}
  operations/
  development/reference/
  decisions/<month>/
  materials/{<month>,evaluations}/
  roadmap/
  proposals/<proposal>/
  _archive/<kind>/...
  packages/mobile/{background,direction,capabilities,...}/
```

**C, permanent subjects.** The independent design in
`MAT-decision-document-layout-moonshot-02` removes the area layer. Assign one stable
subject to each independently governed concern. Area, package and history views derive
from links and metadata. For comparison allow redirects and scoped lookup. Preserve a
single owner for each contract and keep attached files with it.

```text
docs/
  README.md
  direction/{project.md,packages/mobile.md}
  subjects/delegation/{purpose,capabilities,scenarios,ux,interfaces,architecture,design,domain,operations}.md
  subjects/{planning,execution}/interfaces.md
  subjects/shared-writing/{purpose,rules,examples}.md
  glossary/<term>.md
  decisions/<id>.md
  work/{milestones,proposals,evidence,completed}/
```

To cover the full inventory, this comparison assigns system diagrams to a system subject,
usage and contributor guidance to the responsible subjects and support to its parent.
A cross-area use case gets one home and links to the others. Keep work records together,
with terminal status selecting the historical view. The design needs an explicit package
scope even for a locally defined term. A global name alone cannot select the mobile addition.

**D, purpose then kind.** The Host proposed grouping related kinds at the top level.
This version gives contributors separate paths for behavior, system explanation, reference,
rationale and changing work. It keeps kind and area prefixes below each group.

```text
docs/
  README.md
  direction/{steering,intents}/
  behavior/{capabilities,invariants,usecases,ux}/<area>/
  system/{architecture,designs,domain}/
  reference/{background,development,operations}/
  decisions/{records,materials}/
  work/{roadmap,proposals}/
  _archive/<group>/<kind>/...
  packages/mobile/{direction,behavior,system,reference,...}/
```

In D retain the existing area, date and bundle rules inside each kind. The work group
contains live proposals with their local evidence. The decisions group holds durable
rationale and independent studies. A study that informs several choices keeps one home.

## Evolution under the same constraints

| Change | B | C | D |
| --- | --- | --- | --- |
| Add a second Intent using the cost principle | Add one Intent and link the same Steering file. | Add a purpose or passage and link the same project value. | Same links and file count as B. |
| Split retries from delegation | Split the affected Intent and retarget relevant links. Handoff and cost stay put. | Give retries its own subject. Redirect moved fragments. Handoff stays put. | Same edits as B. |
| Move a consuming feature to collaboration | Move its area-scoped file and repair affected paths. Shared direction stays put. | Change area membership. No subject path changes. | Same affected files as B under an extra group. |
| Transfer a design to another area | Move one bundle with its support. Keep its ID. | Change the owner and area metadata. The address stays put. | Move one bundle below `system/designs/`. |
| Add a document kind | One more kind at the root unless it belongs under direction. | Add the role to the subjects that need it. An audit by kind scans subjects or uses the index. | Add a kind in the fitting group. Root breadth stays fixed if a group fits. |
| Retire or reopen a milestone | Move across the root archive boundary with the same ID. | Change lifecycle membership in the derived view. | Mirror the work path under the archive. |
| Apply a mobile-only addition | Link the parent once from the mobile root. | Encode scope at the local owner and link the parent. | Same scope as B inside the selected root. |

**Earlier alternative A.** Keep the current tree and put both direction records in
`direction/<area>/<subject>/`. A can also link a shared value once. A person inspecting
both records for one subject visits one containing directory instead of two in B.
Separately owned Intents in A can use distinct subjects with a common link.
B allows another Intent in the same area without choosing a new subject boundary.
A change to the subject's owning area moves its directory in A. In B a cross-area
principle stays in place even if one of its Intent owners moves.

**What reading costs show.** The measured fixture in `MAT-decision-layout-trials` gives
A and B the same 163 passage words for explicit orchestration and 172 with mobile.
With the same passage selection C and D would read the same words. This is a projection.
No CLI timing or user study was run. D narrows the first choice but adds a directory to
each capability path. C concentrates one subject while an audit across all areas needs a
query or traversal. B scopes all 26 current delivery capabilities with `capabilities/delivery/`.
The seven under `_archive/capabilities/delivery/` fall outside that prefix.
`PROP-invariant-documents` uses this boundary alongside documents and governance.

## Recommendation and reversal conditions

Even with all placement rules open to revision and migration cost excluded, keep the
area prefixes. They state a write boundary directly across many independently governed
subjects. C needs an enumeration or a derived membership check for that same boundary.
`ADR-area-scoped-design-bundles` records the actual need for this scoping. With eleven
cross-area use cases, links remain necessary in all three designs. Derive the subject
view once. Keep the Viewer free to reuse the query result.

Reconsider C if area reassignment repeatedly breaks paths and derived scopes can replace
path-based boundaries reliably. Prefer D if readers repeatedly misroute work at the root
and grouping by purpose fixes those cases without ambiguity between groups. Check both
claims on real edits or reader trials before attributing a time saving to either design.

C and D illustrate the cost of changing the current placement contracts. Neither tree
authorizes a move. Under the selected design, retain `ADR-docs-root-archive-placement`,
`ADR-area-scoped-design-bundles` and the accepted invariant home in
`PROP-invariant-documents`. Keep design support beside its anchor, domain and operations support under
`<ID>/artifacts/` beside the parent, and independent material under its own ID.
Move parent-owned support on retirement and repair live links. Keep the namespace rules of `CAP-DOCS-namespaces`.
The checkout contains no registered package corpus. Mobile is illustrative. Mirror the
eligible document kinds at a registered root. Keep proposals in the project proposal
directory with namespace metadata. Keep dated task bundles under `specs/` outside this tree.
