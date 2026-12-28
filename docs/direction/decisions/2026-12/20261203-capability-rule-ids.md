---
id: ADR-capability-rule-ids
title: Capability rule IDs derive from bold rule names
summary: Every column-0 numbered capability rule with a bold name gets the ID CAP-<AREA>-<slug>#<rule-slug>, computed from the name with no in-text anchor; duplicate slugs in one document are errors.
proposal: SPEC-capability-rule-ids
status: accepted
created_at: 2026-12-03
---

# [ADR-capability-rule-ids] Capability rule IDs derive from bold rule names

Superseded in part by `ADR-invariant-documents`: clauses 1 and 4, that only capability documents have rules and that a rule ID starts with a capability ID.

Superseded in part by `ADR-warning-contract-validation`: Decision Outcome clause 8, the sentence that the contract marker rejects a
stale test marker; a stale marker now warns, and fails only under strict validation.

Superseded in part by `ADR-explicit-rule-ids`: Decision Outcome clause 2, the sentence that text after the closing `**`
never changes the slug, clause 3, the sentence that a name yielding an empty slug is invalid, and clause 7, that no
anchor stores rule IDs; an explicit `{#<id>}` suffix right after the bold name now sets the rule's ID.

## 1. Context & Problem Statement

Capability rules are numbered list items that start with a short bold name, and the `capability-writing` instruction
already asks for that name so that reviews and other documents can point to it. Nothing gives the name an address:
references, evidence tests and lookups can name only a whole capability, and sequence numbers move when rules are
inserted. The user decided that rules get stable IDs `<CAP ID>#<slug>` derived from the rule name, never from sequence
numbers (`SPEC-capability-rule-ids`, direction 1). This decision fixes which items are rules, how the slug is
computed, what a collision is and what a rename does.

At the Planning head the capability documents hold 650 column-0 numbered items with a bold name (584 `N. **Name**:`,
48 `N. **Name.**`, 18 `N. **Name** text`), 226 of them outside the `Business Rules` sections, plus 2 nested ones and
93 numbered items with no bold name. Under the normalization below exactly one pair collides inside a document.

## 2. Decision Drivers

- IDs must survive inserting, removing and reordering rules.
- The later proposals use the ID as a pytest marker string argument and on rule titles next to a planned marker, so
  the slug must be a plain token and must ignore text outside the name.
- No per-rule bookkeeping that a writer can forget: the ID should follow from text the writer already maintains.
- Lowest Development and authoring cost that still detects a broken citation (light checks that surface problems
  are preferred over strict re-verification).

## 3. Considered Options

| Option | Stability | Authoring cost | Fit with direction 1 |
| --- | --- | --- | --- |
| A. Computed from the bold name at parse time, no anchor in the text | Stable under insertion and reordering; changes when the name changes | None beyond the existing bold name; 1 rename for the current collision | Exact |
| B. Explicit anchor written once per rule (for example `{#slug}`), seeded from the name | Survives renames | 650 in-text edits, a second token per rule to keep in step, a check for missing anchors | Partial: the ID stops following the name |
| C. Name prefix (first N words) | Survives edits after the first words | None | Collides more (N=2: 2 groups) and reads worse |

## 4. Decision Outcome

Chosen option: A.

1. **Population**: in a capability document body, every list item that starts at column 0 with `<number>. ` and
   whose text begins with a bold span is a rule. Bullets, indented (nested) items and numbered items without a
   leading bold span are not rules and get no ID; a nested item belongs to the rule that contains it. The section
   heading does not matter. Lines the document model masks for prose references
   (`CAP-DOCS-document-model#prose-exclusions`: fenced and indented code, HTML comments) never yield rules.
2. **Name**: the content of the leading bold span only; text after the closing `**` (the rule body, a planned or
   partial marker, a parenthesis) never changes the slug.
3. **Slug**: keep the text inside code spans and drop their backticks, drop apostrophes (`'` and `’`), decompose to
   ASCII (NFKD, non-ASCII dropped), lowercase, turn each run of characters outside `[a-z0-9]` into one `-`, trim
   `-` at both ends. A valid slug matches `[a-z0-9]+(-[a-z0-9]+)*`; a name that yields an empty slug is invalid.
   No length cap; `capability-writing` asks for short names.
4. **ID**: `<capability ID>#<slug>`, for example `CAP-DOCS-document-lookup#workspace`. The fragment is unique per
   document only; the same slug in two capabilities is two rules.
5. **Extent**: a rule's text runs from its item line to where its list item ends: the line before the next column-0
   list item or heading, or before the first non-blank line that follows a blank line and is neither indented nor a
   list item (a section paragraph or table after the list), or the end of the body. Indented continuation lines and
   nested items belong to it. Lookups use the extent for a rule's
   outgoing references and later proposals for its in-rule citations.
6. **Collisions**: two rules of one document with the same slug are an error of `RULE-capability-rule-ids`; there
   is no automatic suffix, because a suffix would depend on order. The current collision (`Identity` twice in
   `CAP-VIEW-repository-viewer`) is fixed by renaming one rule.
7. **Purely computed**: the index derives rule IDs from the text on every parse; no anchor, frontmatter list or
   generated file stores them.
8. **Renames**: renaming a rule changes its ID, and no rule alias keeps the old slug resolvable (user). The author
   updates every citation of the old ID in the same change. `RULE-document-reference` reports a citation of the old
   ID left in current documents, steering files and quick references, and the contract marker of
   `SPEC-contract-test-marker` rejects a stale test marker. A stale citation in a bundle asset, a source comment or
   docstring, or a historical file (a completed spec, `materials/`) is not reported and stops resolving.
9. **Document renames**: a rule citation written with a document alias (`<old CAP ID>#<slug>`) resolves through the
   document's canonical mapping, and the document rename fix rewrites the ID part and keeps the fragment.

## 5. Consequences

- Good: no in-text migration beyond one rename; IDs are plain `[a-z0-9-]` tokens usable as
  `@pytest.mark.contract("CAP-X#slug")` arguments and beside a `[planned: …]` marker.
- Good: the 93 unnamed numbered items and all bullets stay out, so scope and mapping lists never become rules.
- Good: no rule alias field, alias index or alias fix to build or validate.
- Bad: rewording a bold name changes the ID; every citation of the old ID must be updated in the same change, and
  citations in bundle assets, source comments, docstrings and historical files (completed specs, materials) stop
  resolving without a report.
- Neutral: whether a numbered item is a rule depends only on its bold name, so naming an item creates a rule.

## 6. Confirmation

`RULE-capability-rule-ids` reports invalid and duplicate slugs; `RULE-document-reference` reports a citation whose
slug no rule of the target capability declares; unit tests of the slug function cover code spans, apostrophes,
trailing periods, text after the bold span, fences, nested items and the extent ending before a trailing section
paragraph or table.
