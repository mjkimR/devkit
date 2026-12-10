# Formal document maintenance

- Create/update: compare the retained source identity and statements, sole owner and useful current routes. Give
  independent details their own formal IDs. Regenerate support and check its other users by the shared steps of
  `living-spec-writing`.
- Support location: a DESIGN keeps support files beside `design.md` in its bundle
  `designs/<area>/DESIGN-<slug>/`; a DOMAIN or OPS keeps them in the sibling `<ID>/artifacts/` directory.
- Rename/root move: move a DESIGN's whole bundle directory, or a DOMAIN/OPS file together with its
  `<ID>/artifacts/` directory. For same-kind rename keep the old-ID alias; unchanged-ID area and root moves need
  none. Repair current prose/typed references with `devkit rules fix`, ordinary incoming/support links and relative
  source links inside and outside the moved bundle or support directory. Check global and registered namespace
  destinations, collisions and absence of old folders; an alias never legalizes an orphan.
- Split: allocate every statement, independent detail and retained artifact to exactly one canonical owner. Move
  each support file to its owner's support location and repair links; leave no stale duplicate. Keep an old active
  ID only if it still owns a maintained subject; otherwise retire it and link useful successors. Never alias one ID
  to two nodes.
- Reclassify: retire the old identity and create the receiving kind's canonical node. Transfer sole statement and
  artifact ownership, repair current routes/ordinary links and reject cross-prefix aliases.
- Retire: retain resolvable history and useful successors without ADR supersession fields, and keep source
  provenance by `living-spec-writing`. In the same change as source deletion, remove/replace obsolete DESIGN
  entrypoints while retaining useful live anchors. DOMAIN/OPS use body source/action-owner links. Retired nodes
  remain rule-checked.

Verify canonical/alias resolution, incoming/outgoing refs, namespace selection, actual ordinary link destinations,
source agreement and support bytes after composed operations. Formal reference checks do not prove ordinary links.
