# [RULE-document-reference] Exact Document References

## 1. Overview

Documents refer to each other by full ID, never by Markdown path: `` `ADR-example` `` in prose, the bare ID in a
relation field. An ID survives moves and renames and resolves with one lookup; a path breaks silently and a partial or
ambiguous ID sends an agent to the wrong document. `usecases` and `related_usecases` take `UC` IDs, `capabilities` and
`related_capabilities` `CAP` IDs, `invariants` (only on a capability) `INV` IDs, `spec` a `SPEC` ID and `plan` a `PLAN` ID. List exact proposal anchor IDs
in a milestone's optional `proposals` list. Each proposal may appear once across all milestones, including closed
milestones and other namespaces. Remove the entry when the proposal leaves the backlog. Use `depends_on` for an acyclic list of `MS` IDs on
milestones or `PROP-` and `SPEC-` anchor IDs on proposals and specs. Completed and returned attempts have no
live outgoing dependencies. A returned attempt cannot satisfy a prerequisite.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the targeted documents (Markdown files under `docs/` and `specs/` whose frontmatter declares a
  well-formed ID): their relation fields, the `` `ID` `` and `[ID]` references in their prose, and their relative
  Markdown links. Provenance fields need no existing target: a spec's `proposal:` is not checked, and an anchor's
  `decomposed_from` and `supersedes` must only be `PROP-` IDs.
- **Milestone independence**: keep concrete milestone IDs inside milestone documents. This check reads raw
  Markdown in `docs/`, `specs/` and configured quick references, including frontmatter, plain text, links, code,
  materials, history and files without an ID. The masking and history exclusions below apply to other references.
  Use `MS-<slug>` for syntax and state the relevant facts in other documents. File paths recorded as
  `targets[].file` in a spec's `reconcile.md` or `target-docs.md` are change evidence.
  The project handoff note `.devkit/adaptive-dev.md` may mention milestones without assigning membership.
- **Glossary Owners**: additionally, `docs/reference/background/glossary.md` and each registered namespace's
  `docs/packages/<name>/reference/background/glossary.md` are checked without adding an ID or indexing them.
  In five-column tables headed `Term | Definition | Owner | Avoid | Code identifiers`, followed by a Markdown
  separator row, full IDs in backticks or brackets in the `Owner` cell must resolve uniquely. Empty owners and
  non-reference text are allowed. Uniquely resolving aliases are fixable without changing the reference delimiters or table layout; there are no reference-graph edges;
  legacy tables are outside this extension. The header fixes the Owner column even when rows omit trailing cells or
  add surplus cells. The same prose masking, targeting, exclusions and snapshot cache apply.
- **Background files**: every backtick-quoted full ID in the visible text of the Markdown files directly in
  `docs/reference/background/`, or in `docs/packages/<name>/reference/background/` of a namespace registered in `[[tool.docs.namespaces]]`
  (other than `README.md`), the root and namespace glossaries included, must resolve uniquely and must not be an alias.
  These files have no ID and stay out of the index; uniquely resolving code-span aliases are fixable without reference-graph edges. An ID already checked
  as a glossary Owner in the same file and line is reported once.
- **Quick references**: every backtick-quoted full ID in the visible text of the ID-free Markdown files the
  `quick_references` setting matches (by default developer references, installation guides, package and tool
  READMEs and `LOCAL.md` beside each of the six fixed guides) must resolve uniquely. The rule reports and can fix aliases. A matching file that declares an
  ID under `docs/` or `specs/` is checked once, as a document, and background files keep their own check. These files
  stay out of the index: no reference-graph edges. Other ID-free files are outside both extensions.
- **What is not**: reference extraction skips code fences, indented code, inline code other than a single ID, HTML
  comments, escapes, link labels, `~~strikethrough~~` (a historical mention of a removed document stays allowed
  there) and a heading's own ID. External URLs, images, code files, documents without IDs, links with a fragment or
  query and root-relative links keep Markdown links. Materials (`docs/reference/materials/`, any `/materials/` directory)
  except `docs/reference/materials/LOCAL.md` are free-form. Their prose and unrelated fields are not checked, while explicitly declared related_designs,
  related_domains and related_operations retain the typed role-reference contract.
- **History**: completed spec bundles and valid returned Adaptive attempts, except for live feedback,
  and `done` or `dropped` milestones are
  history: checked only when named as explicit targets, without the `[ID]`, handoff and alias findings, and never
  rewritten. A handed-off `PROP-<slug>` there, in prose or in `depends_on`, resolves silently through its spec: the
  reference was valid when written. A `PROP-<slug>` with no matching spec is still reported. A missing `FB-*` ID is allowed in history; ambiguous feedback IDs remain errors.
- **Aliases**: a document may declare previous or alternate IDs in `aliases`. A
  reference resolves through one canonical mapping: a declared ID always wins, and an alias resolves only when exactly
  one document declares it and no document has it as its ID. A reference written with another document's alias is
  reported in current documents, decision records (ADRs and PADRs) included. A document mentioning its own alias is not reported.
- **Declarations**: the duplicate-ID, shared-slug and alias checks (shape and collisions) cover every targeted
  document, materials and completed specs included.
- **Rule citations**: a rule of a capability or invariant document is cited as `` `<document ID>#<slug>` `` (or in brackets): a reference to the
  document that also names one of its rules, the slug written in the rule's explicit `{#<id>}` or else computed
  from its bold name. In documents, background files and quick references the fragment must be a valid slug (`[a-z0-9]`
  words joined by `-`) of a rule the resolved document declares. A rename changes a rule's ID and no alias keeps the old one, so a stale citation in a
  completed spec or a material is not reported; one in a bundle asset, a source comment or a docstring is outside the
  rule.
- **Knowledge citations**. Use `` `KN-example#pivot` `` for one glossary entry.
  Resolve the ID first, then use the exact key from that glossary's heading.
  In a knowledge document, list only knowledge IDs under `related`.
  Cite a local evidence source with a material ID that resolves to one document.
  The reserved knowledge topic `materials` gets only a placement check.
  Ordinary knowledge in a package named `materials` follows the same rules as global knowledge.
- **Planned markers**: a rule's `[planned]` marker names no document. Text after the keyword of a
  malformed `[planned: <ID>]` is no reference, so this rule neither reports nor rewrites it; where a hygiene
  extension is installed, `devkit rules check -p hygiene` shows the malformed marker as a notice.

## 2. Cause of Violation

- A relation field of the wrong shape: `<field> must be a list of IDs` (list fields), `<field> must be one ID`
  (`spec`, `plan` and the provenance fields `proposal`, `decomposed_from`, `supersedes`) or `<field>
  must contain string IDs`.
- A relation field on the wrong document: `proposals is valid only on milestones`, `depends_on is valid
  only on milestones and proposal/spec anchors`, `invariants is valid only on capabilities`.
- A value that is not a full ID: `<field> must contain a full document ID, got '<value>'`.
- An ID of the wrong kind: `<field> takes <PREFIX>- IDs, got <ID>` (`decomposed_from` and `supersedes`: `<field>
  takes PROP- IDs, got '<value>'`).
- An obsolete `milestone` field, a repeated proposal, an alias, missing or auxiliary proposal in `proposals`,
  or a proposal claimed by multiple milestones. Move membership to one milestone by hand. The fixer never
  turns a member into a spec.
- A `depends_on` chain that returns to a milestone, reported on each targeted milestone in the cycle: `milestone
  dependency cycle includes <ID>`.
- `[ID]` in prose (fixable): `` prose reference <ID> must be written `<ID>`, not [<ID>] ``; a bracket rule citation
  reads the same with `<document ID>#<slug>`.
- A rule citation whose fragment is not a valid slug: `rule citation <document ID>#<fragment> has no valid slug ([a-z0-9]
  words joined by '-')`; or whose slug the document does not declare: `<document ID> declares no rule <slug>`.
- A malformed, missing or repeated glossary key gives `<ID>#<key> does not resolve` with the reason.
- A `PROP-<slug>` reference in a current document that no longer resolves while exactly one formal `SPEC-<slug>` exists
  (fixable), typically added on another branch after the handoff: `` <ID> was handed off; reference `SPEC-<slug>` ``.
- A reference to an ID no document declares: `no document has the ID <ID>`; or that several declare: `<ID> is declared
  by <n> documents: <paths>`; or an alias that several documents declare: `<ID> is an alias declared by <n>
  documents: <paths>`.
- A reference written with an alias (fixable): `` <alias> is an alias of <ID>; reference `<ID>` ``. A glossary
  Owner naming an alias (fixable): `` Owner <alias> is an alias of <ID>; name `<ID>` ``; another ID cited in a
  background file (fixable): `` <alias> is an alias of <ID>; name `<ID>` ``. An alias cited in a quick reference
  (fixable) reads like one in a document. An unresolved ID cited in a background file or a quick reference reads like
  one in a document.
- A malformed `aliases` field, reported at the item: `aliases must be a list of IDs`, `aliases must contain string
  IDs`, `aliases must contain full document IDs, got '<value>'`, `alias <ID> must have the document's own prefix
  <PREFIX>-`, `alias <ID> is the document's own ID`, `alias <ID> is repeated`, or `alias <ID> has a date- or
  number-based form; use a slug ID` (the forms `RULE-id-convention` reports).
- An alias another document declares as its ID, or that several documents declare, reported at line 1 of every
  document involved: `alias <ID> collides: it is declared by <paths>`. The declared ID keeps winning; a reference to
  the alias is left as it is.
- A relative Markdown link to a document that has an ID: `` internal document link <target> must be the ID `<ID>` ``.
- An ID declared by several documents, reported at line 1 of each: `<ID> is declared by <n> documents: <paths>`.
- A `PROP-<slug>` beside a `SPEC-<slug>` (declared or an alias), reported on the proposal: `PROP-<slug> shares its slug with SPEC-<slug>
  (<path>); a proposal and a spec cannot share a slug`. Handoff deletes the proposal, so the pair is an unfinished
  handoff or a reused slug.

## 3. Remediation

- For a knowledge citation, `devkit rules fix` keeps the entry fragment when replacing brackets or an alias.
  If the key changed or the entry became a page, update every current citation in the same change.
  Check the result with `devkit docs resolve <address>`.

- **Autofix**: `devkit rules fix` converts `[ID]` to `` `ID` `` (a rule citation whole, its fragment kept), replaces a handed-off `PROP-<slug>` with the
  canonical ID of `SPEC-<slug>` and an alias reference with the canonical ID, keeping a quoted frontmatter value's
  quote style; decision records (ADRs and PADRs) are rewritten like any current document, and so are the code-span
  alias citations of background files and quick references. It also replaces aliases in root and registered namespace glossary Owner cells,
  preserving backtick or bracket delimiters and table layout. It never changes a spec's `proposal:` provenance field, an `aliases` entry,
  a plain-text ID, skips history, conflicting workspace anchors and files that are not valid UTF-8. Adaptive pickup
  evidence never authorizes a handoff rewrite. On materials it rewrites only the three typed role fields, and writes
  only the targets when the run names any. A rename spec writes the old IDs as plain text, so the fix leaves its
  mapping table intact.
- **By hand**: a missing or duplicated ID is fixed by hand; the rule never guesses which document was meant. Find a
  document's path with `devkit docs resolve <ID>` and what references it with `devkit docs refs <ID> --direction in`.
  Create the intended document or correct the exact ID; give each document its own ID, then update the references to
  it; replace a document link with the target's ID; remove an already handed-off proposal or rename it to an unused
  slug; remove a `depends_on` edge to break a cycle; keep a colliding alias on one document only, and correct a
  malformed `aliases` item to a previous ID of the document with its own prefix. Correct a rule citation's slug to a
  rule the document declares (`devkit docs resolve <document ID>#<slug>` confirms it); after a rule rename, cite the new
  ID.
- **Related**: before renaming a document, read the `docs:living-spec-writing` instruction (References) for the
  rename steps.

## 4. Configuration

`[rules.settings.RULE-document-reference]`:

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `quick_references` | list of path patterns | `docs/reference/development/**/*.md`, `guides/**/*.md`, `packages/*/README.md`, `tools/*/README.md` and the six fixed guides’ sibling `LOCAL.md` paths | The ID-free Markdown files whose cited IDs are checked, in the `**` grammar of `[rules] exclude`; `[]` turns the check off. An invalid pattern fails the run with `RULES_SETTINGS_INVALID`. |

## 5. Exceptions

No inline suppression. Mention a removed document in `~~strikethrough~~`, or keep free-form notes under a
`materials/` directory; `[rules] exclude` removes a file from every rule. For other kinds, write an example or placeholder ID in a
quick reference as plain text or in a code block.

## 6. Example

```markdown
See `ADR-example`.
```

```yaml
capabilities:
  - CAP-AREA-example
```

## Formal roles

related_designs, related_domains and related_operations are typed lists on any indexed kind. Reject malformed shapes, wrong prefixes, missing targets and repeated canonical targets. Same-prefix aliases are identity, never edges; current references are canonically rewritten. Role relations have no reciprocal or cycle obligation.
