---
reconcile_id: REC-intent-applicability-and-purpose
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-choice-identity/design.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-intent-coverage-and-purpose.md
    resolution: modified
related_designs: [DESIGN-choice-identity]
formal_docs:
  domain: "none: The reader derives matches for one lookup. The existing whole-record trade-off and its lifecycle are unchanged."
  operations: "none: The author repairs the identified source and repeats the same read. No external operator or recovery process changes."
---

# Reconciliation of `SPEC-intent-applicability-and-purpose`

## Delivered behavior and evidence

- `CAP-DOCS-document-model` owns the four author declarations. Intent writing and the template
  explain both additions and require human support for each association. The author checks that
  a decision covers the actor, effect and scope. The parser checks syntax and source identity.
- `CAP-DOCS-document-lookup` owns the seven explained selection rules. The command reference
  lists inputs and output fields. The package README shows both paths in one query.
  `UC-find-the-right-documents` covers the operator's comparison, broken link and conflict.
  No current rules replace a planned target. The model's marker examples are syntax descriptions.
- `ADR-intent-coverage-and-purpose` §4 now cites the six delivered rules it anticipated.
  No decision changed. `ARCH-05-2-components` names the reader in the existing documents feature.
  The entrypoint owner, optional engine, graph schema, package edges and request ownership stay unchanged.

## Responsibilities

`DESIGN-choice-identity` maps the header and lines to a single lookup snapshot. Compared
`ChoicesUseCase`, the choice models and repositories, and the choice, coverage and purpose services
with the cart example and tests. AC-01 verifies the application key and all seven reasons.
AC-04 checks fresh offsets and paths after edits, shared ancestry, isolation of bad links and
the graph schema comparison. No support artifact is generated. `ADR-intent-records` still
owns the identity of the decision. The same owner survives the area move. The service keeps
`DOCS_CHOICES_INCOMPLETE` for author repairs, including a bad parent with a usable child.

## Delivery limits

AC-02 retains legacy queries. AC-03 distinguishes a qualifying consumer from a path hit.
AC-05 retains direct discovery and Adaptive discretion in the shipped guidance. See the
worked verification in `SPEC-intent-applicability-and-purpose` §6 for the human decisions.
No source feedback or explicit deferred work was carried.

## Entrypoints

Keep the existing capability entrypoints. Add the choice command for the use case, plus
the coverage and ancestry services for the design. The remaining candidates are tests,
support modules, package guidance, or existing entrypoints. None is a better starting point.
