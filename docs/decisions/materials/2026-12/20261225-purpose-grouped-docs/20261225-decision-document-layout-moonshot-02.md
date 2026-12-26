---
id: MAT-decision-document-layout-moonshot-02
title: Permanent subject addresses across the whole documentation tree
summary: "A brief-only alternative groups independently governed subjects under stable addresses. Compare the cost of area transfers, splits and finding shared rules with directories organized by kind."
created_at: 2026-12-25
---

# [MAT-decision-document-layout-moonshot-02] Permanent subject addresses across the whole documentation tree

isolation: brief only

The Host commissioned the design in a fresh context with emulated isolation.
The designer reported no tools, repository reads, edits or delegation.

## Returned design

Give each independently governed subject a permanent address. Use typed links to assemble
area, package, audience and lifecycle views in the Viewer. The README points to values,
priorities and package direction. Create only the files a subject needs.

```text
docs/
  README.md
  direction/{project.md,packages/<package-id>.md}
  subjects/
    delegation/{purpose,capabilities,scenarios,ux,interfaces,architecture,design,domain,operations}.md
    planning/interfaces.md
    execution/interfaces.md
    shared-writing/{purpose,rules,examples}.md
  glossary/<term-id>.md
  decisions/<decision-id>.md
  work/{milestones/<id>.md,proposals/<id>.md,evidence/<id>/,completed/<id>.md}
```

Keep the subject ID across renames. Record owner, aliases and consumers with its purpose.
Give each reusable rule or interface one home and stable fragment. Planning and execution
reference `subjects/delegation/interfaces.md#handoff` and own their local behavior. Packages
adopt `subjects/shared-writing/rules.md#instructions`.

Build the index from explicit links and applicability. Read purpose, applicable commitments,
active choices and interface fragments on demand. Follow required links transitively.
Offer reverse paths to history and work. Extract retries to `subjects/retries/`, preserving
rule IDs and redirecting addresses. Leave handoff in place. Transfer shared writing by
changing owner and area metadata alone.

An omitted link can hide a binding rule. Check the generated index against expected consumers.
Measure lost obligations, unrelated text, address changes on splits or transfers and the path
to a decision and its evidence. This assumes stable IDs, fragment retrieval, typed links,
redirects, an index and accountable owners.

## Disposition

- **Better, adopted.** Compare expected consumers independently with the reverse view.
  Include an omitted adoption that leaves no broken link. Test the untouched handoff when
  retries split out. Preserve stable subject keys across owner moves.
- **No better.** A second editable consumer list can disagree with adoption at the consumer.
  Derive the reverse set. Transitive adoption without a matching owner scope would give
  Adaptive the explicit coordinator's obligation in `MAT-decision-layout-trials`.
- **Lacked context.** A single flat work document omits proposal envelopes and their lifecycle.
  `CAP-DLV-proposal-planning` owns those records. A package's background, synonyms and local
  additions need scoped reads under `CAP-DOCS-namespaces`. A global glossary split by term
  would still need those scopes. Dated ADR history and completed specs have different
  readers and lifetimes. Keep work evidence and snapshots with their owners.
- **Lacked context.** `SPEC-invariant-documents` records one-way adoption, complete subject
  transfer and the accepted invariant home. Under `ADR-capability-rule-ids` a rule moved to
  another document changes its qualified ID. Repair current references. The comparison in
  `MAT-decision-tree-options` also evaluates the design with redirects available.
- **No improvement even with the rules relaxed.** Stable subject paths avoid moves when
  an area changes. The trade-off is losing direct area boundaries for work spanning
  multiple subjects. `MAT-decision-tree-options` compares this with area-scoped placement
  using actual work boundaries. This judgment holds even if the placement decisions
  can be replaced and migration is free.
