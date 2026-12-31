# [RULE-id-convention] Slug Identifier Convention

## 1. Overview

A document's ID is a slug derived from its path. Dates order dated documents in their partitions; they are never part
of an ID, and neither are sequence numbers: they collide across parallel branches and make references ambiguous.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the identifier targets below (path, frontmatter ID, `area`, heading token, uniqueness), and
  every Markdown file under `docs/` and `specs/` for date- or number-based references. Outside knowledge,
  `README.md` files get reference checks only. Under knowledge, use a page or glossary filename.
- **What is not**: files and directories whose name starts with `.`; references in `docs/reference/materials/` and a namespace's `docs/packages/<name>/reference/materials/`; references
  in the remark stores `docs/remarks/` and `docs/packages/<name>/remarks/`; references
  inside code blocks, indented code, inline code, HTML comments and escapes. Markdown link labels and targets are
  checked.
- **Targeting**: violations are reported in the targeted files; duplicates are detected across the whole workspace,
  namespaces included. Completed bundles and valid returned Adaptive attempts are checked only when explicitly
  targeted and never rewritten, except for live feedback.
- Keep the dated path and matching `SPEC-` ID for an Adaptive workspace. Leave its body free-form.
  The rule checks references without requiring a heading or treating its first token as the workspace ID.

### Dated Partitions: ADR, Change Spec, Feedback

| Document | Path | ID |
| :--- | :--- | :--- |
| ADR | `docs/direction/decisions/{YYYY-MM}/{YYYYMMDD}-{slug}.md` | `ADR-{slug}` |
| Spec bundle | `specs/{YYYY-MM}/{YYYYMMDD}-{slug}/spec.md`, `plan.md`, `tasks.md`, `reconcile.md` | `SPEC-{slug}`, `PLAN-{slug}`, `TASKS-{slug}`, `reconcile_id: REC-{slug}` |
| Feedback in a bundle | `specs/{YYYY-MM}/{YYYYMMDD}-{slug}/feedback/{name}.md` | `FB-{name}` |
| Proposal feedback | `docs/work/proposals/PROP-{slug}/feedback/{name}.md` | `FB-{name}` |
| Month-level feedback | `specs/{YYYY-MM}/feedback/{YYYYMMDD}-{name}.md` | `FB-{name}` |

`{slug}` and `{name}` are kebab-case and their first segment must contain a letter (`20261014-2024-budget` would
give `ADR-2024-budget`, which reads as the number-based `ADR-2024`; write `20261014-budget-2024`). The `{YYYY-MM}`
partition must match the date prefix. A feedback file inside a bundle has no date prefix.

### Living Spec and Roadmap: Capability, Use Case, Architecture, Milestone

Keep shared READMEs in the six project directories managed by `RULE-docs-entrypoint`.
An optional sibling `LOCAL.md` there needs no ID. This exception does not extend to subdirectories
or package namespaces.

The ID is the file stem:

| Document | Path | Also required |
| :--- | :--- | :--- |
| Capability | `docs/behavior/capabilities/{area}/CAP-{AREA}-{slug}.md` | `{AREA}` upper-case letters and digits; `area: {area}` |
| Use case | `docs/behavior/usecases/{area}/UC-{slug}.md` | `area: {area}` matches the parent directory |
| Invariant document | `docs/direction/invariants/{area}/INV-{slug}.md` | `area: {area}`; its support, the model included, under `INV-{slug}/` beside it |
| Architecture | `docs/system/architecture/ARCH-{slug}.md` or `ARCH-{NN}[-{n}]-{slug}.md` | `{NN}` an arc42 chapter, `{n}` a sub-document (1-9) |
| Milestone | `MS-{slug}.md` under `docs/work/roadmap/` or `docs/packages/<name>/work/roadmap/` of a registered namespace for planned/active; under that docs root's `_archive/work/roadmap/` for done/dropped | no other nesting; an unregistered `docs/packages/<name>/work/roadmap/` is misplaced; a milestone in `work/roadmap/_archive/` is misplaced and excluded from the index |

The first segment of `{slug}` must contain a letter: `CAP-HARN-001-foo` and `UC-010-bar` are sequence numbers.
`{NN}` is an arc42 chapter `01`-`11` in arc42's order (`05-1` containers, `05-2` components), except `09` (decisions
live in `docs/direction/decisions/`); `12` (the glossary) is `docs/reference/background/glossary.md`. A deep-dive outside the chapters is
`ARCH-{slug}`. Chapters: 01 Introduction and Goals, 02 Architecture Constraints, 03 System Scope and Context (C4 L1),
04 Solution Strategy, 05 Building Block View, 06 Runtime View, 07 Deployment View, 08 Cross-cutting Concepts, 09
Architecture Decisions, 10 Quality Requirements, 11 Risks and Technical Debts, 12 Glossary.

In a monorepo, a package registered in `[[tool.docs.namespaces]]` of `.devkit/config.toml` keeps its Living Spec
under `docs/packages/<name>/` with the same layout (`behavior/capabilities/`, `behavior/usecases/`, `system/architecture/`). IDs are
repository-wide, so a slug is unique across `docs/` and every package.

### Knowledge

- In a global or registered package docs root, use `reference/knowledge/<topic>/KN-<slug>.md` for a page.
- Match the page ID to its file stem.
- For a glossary, use `reference/knowledge/<topic>/glossary.md` and give it a unique `KN-<slug>` ID.
- Use lowercase ASCII letters and digits in topics, slugs and entry keys.
- Separate words with single hyphens and include a letter in the first word.
- Choose another topic for `materials` and another filename for a page ending in `-template.md`.
- Give each glossary entry a unique local key in `## <English name> {#<key>}`.
- Repair knowledge IDs and keys by hand and update current citations.

### Archive placement

A retired capability, invariant, use case, UX, architecture, design, domain or operations document lives in its docs root's
`_archive/`; a planned or active document, or a planned or active milestone, never does. An archive holds only `behavior/capabilities/`, `behavior/usecases/`, `behavior/ux/`, `system/architecture/`,
`system/designs/`, `system/domain/`, `reference/operations/`, `direction/invariants/` and `work/roadmap/`. An archived file is checked by its logical path, the same path
without `_archive/`, so it gets the findings and fixes of the same file in place.

## 2. Cause of Violation

- A path off the convention above (wrong depth, an undated or misdated partition, a non-kebab-case name, a dated
  feedback name inside a bundle, a slug whose first segment is a date or sequence number, chapter 09 or 12, a
  capability or use case outside an area directory, a milestone outside the roadmap root and the archive's
  `work/roadmap/` of `docs/` and every registered `docs/packages/<name>/`): `Invalid partition path: <what the path must
  be>`. Nothing else is reported for the file until it is moved.
- A location that disagrees with the status (not fixable, reported in addition to the file's other findings):
  `Status "<status>" requires the archive: expected <path>` for a retired document or a done or dropped milestone
  or `Status "<status>" requires a location outside the
  archive: expected <path>` for a planned or active one.
- An indexed document under an archive outside its archivable directories (not fixable): `Invalid partition path:
  document is misplaced under the archive <archive>/, which holds only ...`.
- No frontmatter (or one never closed): `Missing YAML frontmatter; expected <field>: <ID>`.
- A frontmatter `id` (`reconcile_id` in `reconcile.md`) other than the path requires (fixable): `Frontmatter <field>
  is "<declared>" but the path requires "<ID>"`.
- A capability's, use case's, UX document's, design's or domain document's `area` other than its area directory
  (fixable): `Frontmatter area is "<area>" but the directory requires "<directory>"`.
- A first `# ` heading opened by an `[ID]` or `` `ID` `` token that is not the ID (fixable; in a spec bundle file
  the token may follow a leading label, `` # Technical Plan: `SPEC-{slug}` ``, and a plan, tasks or reconcile heading
  may name `SPEC-{slug}`): `Heading token [<token>] does not match identifier <ID>[ or <ID>]`. An ID later in the
  heading is a reference and is never rewritten.
- Outside spec bundle files (`spec.md`, `plan.md`, `tasks.md`, `reconcile.md`), a first `# ` heading that does not
  open with an ID token but names an ID of the document's own kind (`# Capability [CAP-X-old] Title`):
  `Heading does not open with the document's own ID <ID> but names [<token>]`. Reported, not fixed: rewrite the
  heading as `# [<ID>] <title>`.
- An ADR, spec or Living Spec ID that another file's path also derives: `Identifier <ID> is duplicated across
  <paths>`. Slugs are unique per document type across partitions and areas. Duplicate `FB-` IDs are reported by
  `RULE-document-reference`.
- A date- or number-based reference in the frontmatter or prose: `Date- or number-based identifier reference
  "<reference>"`, for `SPEC-20261006`, `FB-20261006`, `ADR-0006`, `PADR-0001`, `UC-010`, `CAP-HARN-007`, or `ARCH-06`
  (also `ARCH-05-2`) without a slug.

## 3. Remediation

1. Move the file to the required path (for a Living Spec document or milestone, the ID is the file stem, for a design
   the bundle directory name; for a dated document, use the decision or start date). `devkit rules fix` never moves
   files; `devkit docs resolve <ID>` finds a document by ID. For a placement finding, move the file to the expected
   path the finding names, by the retire steps of the `docs:living-spec-writing` instruction (Current State and
   History), or correct the status.
2. **Autofix**: `devkit rules fix` sets the `id` / `reconcile_id` and `area` lines (inserting a missing one: the ID as
   the first header line, `area` after the `id` line) and rewrites the heading token (in a spec bundle file, to
   `SPEC-{slug}`). It never moves a file or changes lifecycle status, never renames a duplicate slug, never
   rewrites a reference and needs the frontmatter to exist for the field fixes.
   It skips history, conflicting workspace anchors and files that are not valid UTF-8.
   It writes only the targets when the run names any.
3. Add missing frontmatter with the ID, `title` and `status`; rename one of two duplicate slugs.
4. Replace date- or number-based references with the slug ID by hand, written as `` `ADR-{slug}` ``,
   `` `SPEC-{slug}` ``, `` `CAP-{AREA}-{slug}` ``, `` `UC-{slug}` `` or `` `ARCH-{NN}-{slug}` `` in prose.

When rewriting a reference, run `devkit rules explain RULE-document-reference` for where a full ID, an exact field ID
or an ordinary link belongs.

## 4. Configuration

No settings. Namespaces come from `[[tool.docs.namespaces]]` in `.devkit/config.toml`.

## 5. Exceptions

No inline suppression. Quote an old date- or number-based identifier inside inline code or a code block, or keep it
in a `materials/` directory; `[rules] exclude` removes a file from every rule.

## Formal roles

Formal role documents live in a global or registered namespace docs root:

| Document | Path | Also required |
| :--- | :--- | :--- |
| Design | `system/designs/{area}/DESIGN-{slug}/design.md` | the ID is the bundle directory name; `area: {area}` |
| Domain | `system/domain/{area}/DOMAIN-{slug}.md` | the ID is the file stem; `area: {area}` |
| Operations | `reference/operations/OPS-{slug}.md` | the ID is the file stem; no `area` |

Their first H1 is `# [ID] title` matching metadata. Independent Markdown details require peer IDs (a peer bundle for
a design). Every other file of a design bundle, at any depth, is parent-owned support of its `design.md`; domain and
operations support lives under `{ID}/artifacts/` beside the document, in its directory. Supporting Markdown is
ID-free and names its parent; binary support needs no fake ID. `README.md` is exempt in area directories and bundles;
a `README.md` under `{ID}/artifacts/` is supporting Markdown.

- Identified Markdown inside a design bundle, a nested `DESIGN-{slug}/design.md` included: `Invalid partition path:
  identified Markdown inside a DESIGN bundle is a stray; only its design.md anchor carries an ID`. Promote it to a
  peer bundle with its own ID, or remove its ID and name the parent.
- A bundle file whose bundle has no `design.md` with the bundle directory name as its ID: `Invalid partition path:
  bundle has no eligible design.md anchor whose ID is the bundle directory name`.
- A flat design or domain path, or a design file directly in an area directory: `Invalid partition path: Design
  must be stored at <root>/system/designs/{area}/DESIGN-{word-led-slug}/design.md` (`Domain must be stored at
  <root>/system/domain/{area}/DOMAIN-{word-led-slug}.md`).
- A non-Markdown file other than a dotfile such as `.gitkeep` under a role directory that fits no document or
  support path of its kind, such as one left at the flat `system/domain/{ID}/artifacts/` path: `Invalid partition path:
  file under <root>/system/domain/ fits no DOMAIN document or support path`. Move it to `<root>/system/domain/{area}/{ID}/artifacts/` beside its document, or remove it.
- Orphan domain or operations support and ID-bearing support fail. Fix never moves files; it writes the bundle
  directory name as a design's `id` and the area directory as `area`.
