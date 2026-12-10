---
reconcile_id: REC-adaptive-glob-scopes
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: the change adds a path pattern syntax to two existing inputs and no domain entity, term or invariant; no docs/domains document names boundary scopes"
  operations: "none: no deployment, runtime service, schedule or operational procedure changes; boundary records stay transient files under the common Git directory"
---

# Reconcile: `SPEC-adaptive-glob-scopes`

## Targets

- `CAP-DLV-adaptive-kernel`: rule `extension-validation` lists a malformed `boundary.hub_only` pattern and a pattern
  under `schema = 1`; rule `literal-scope` narrowed to entries without a glob character; new rule
  `glob-scope` (pattern dialect, coverage of a path or its ancestor directory, exact overlap); the `boundary snapshot`
  flag reads `--scope <entry>...`; the `--scope` interface bullet lists the pattern refusals; the extension `schema`
  limit accepts `1` or `2` and states that a `boundary.hub_only` pattern needs `schema = 2`; the frontmatter
  `entrypoints` add `packages/devkit-adaptive/src/devkit_adaptive/utils/`, the new home of the dialect.
- `DESIGN-adaptive-extension-schema`: extension file section covers schemas 1 and 2 (the `schema` and
  `boundary.hub_only` rows, the project table sentence); new "Path patterns" table; boundary record `schema` (1 for
  literal-only, 2 with a pattern) and `scope` rows; the refusal sentence for a schema that does not match its scope;
  the "Path patterns" Invalid row names the code of each input; the authority boundary cites `CAP-DLV-adaptive-kernel#glob-scope`.
- `docs/development/reference/adaptive.md`: the `boundary snapshot --scope` row restates the entry forms, refusals
  and record schema.
- `UC-extend-adaptive-development`: step 3 names pattern Host-only paths under `schema = 2`; extension 4a lists the
  two pattern refusals; the acceptance Rules cite `CAP-DLV-adaptive-kernel#glob-scope`.

## Design, domain and operations

- Design: `DESIGN-adaptive-extension-schema` is the format owner of both versioned files (extension file and boundary
  record) and of the pattern dialect table; updated as listed. Its `entrypoints` gain
  `packages/devkit-adaptive/src/devkit_adaptive/utils/patterns.py`, the source of the "Path patterns" table; test
  paths the derivation proposed are rejected (not reading starts). `CAP-DLV-adaptive-kernel` gains the `utils/`
  directory and `UC-extend-adaptive-development` keeps its entrypoints.
- Architecture: `ARCH-05-2-components` allows an optional package `utils/` technical helper and names the
  `devkit_adaptive` features, edges and public modules; the change adds no feature, edge or public module, so it is
  unaffected (`devkit rules check` passes the layering rules).
- Decisions: `ADR-adaptive-extension-points` requires a new schema version for a change of the published extension
  schema 1; the change adds schema 2 and leaves schema 1 unchanged, so the decision holds and needs no edit.

## Planned direction

The targets hold no `[planned]` rule and no `status: planned` frontmatter; nothing to deliver or keep.

## Deferred work and source feedback

No source feedback. Non-goals (globs in check `paths`, `docs.ignore` and `plan --paths`; coordinator guidance; a
shared matcher package) are excluded scope, not deferred work.
