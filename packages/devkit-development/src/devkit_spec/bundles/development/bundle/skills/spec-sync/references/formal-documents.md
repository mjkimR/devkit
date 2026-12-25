# Formal document maintenance

Formal documents are DESIGN, DOMAIN and OPS documents. An ordinary link is a plain Markdown link to a path; a formal
reference is a typed ID reference that `devkit rules check` resolves. Formal reference checks never prove ordinary
links.

- Create/update: compare the retained statements with their source identity (the code paths or artifacts the
  document describes), and keep one owner per statement and only the routes a reader still uses. Give independent
  details their own formal IDs. Regenerate support and check its other users by the shared steps of
  `living-spec-writing`.
- Support location: a DESIGN keeps support files beside `design.md` in its bundle
  `system/designs/<area>/DESIGN-<slug>/`; a DOMAIN or OPS keeps them in the sibling `<ID>/artifacts/` directory.
- Rename/root move: move a DESIGN's whole bundle directory, or a DOMAIN/OPS file together with its
  `<ID>/artifacts/` directory.
  - For a same-kind rename, keep the old-ID alias; a move of area or docs root that keeps the ID needs none.
  - Repair typed references and current prose with `devkit rules fix`. Repair by hand the ordinary incoming and
    support links and the relative source links, inside and outside the moved bundle or support directory.
  - Check the global and registered namespace destinations for collisions, and confirm the old folders are gone.
  - An alias resolves an old ID only; it never excuses an orphaned document or file.
- Split: allocate every statement, independent detail and retained artifact to exactly one canonical owner. Move
  each support file to its owner's support location and repair links; leave no stale duplicate. Keep an old active
  ID only if it still owns a maintained subject; otherwise retire it and link useful successors. Never alias one ID
  to two nodes.
- Reclassify: retire the old identity and create the receiving kind's canonical node. Transfer sole statement and
  artifact ownership, repair current routes and ordinary links, and reject an alias across ID prefixes.
- Retire: keep resolvable history and links to useful successors, without ADR supersession fields, and keep source
  provenance by `living-spec-writing`. In the change that deletes the source, remove or replace obsolete DESIGN
  entrypoints and keep live anchors still in use. A DOMAIN or OPS links its source and action owner in the body.
  Retired nodes stay under rule checks.

After all operations, verify:

- `devkit docs resolve <ID>` prints the new path for each canonical ID and each kept alias.
- `devkit docs refs <ID> --direction in` and `devkit docs refs <ID>` list no stale or missing reference, and each
  reference resolves in the intended namespace.
- Every ordinary link you touched opens an existing destination.
- Statements agree with the source, and each support file's content matches its source after the moves.
- `devkit rules check --staged` reports no errors.
