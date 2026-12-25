# Rule ID Planning evidence

Measured at the Planning head of `plan-capability-rule-ids` (first commit `eb89681af`) by the scouts recorded as
historical Git `881cd1e25fd4158f18531b129bafdfa6563b090e:docs/proposals/PROP-capability-rule-ids/envelopes/scout-01.yaml` and historical Git `881cd1e25fd4158f18531b129bafdfa6563b090e:docs/proposals/PROP-capability-rule-ids/envelopes/scout-02.yaml`.

## Rule population

| Measure | Count |
| --- | --- |
| Capability documents (`docs/capabilities/**/CAP-*.md`; no namespace capabilities exist) | 59 |
| Column-0 numbered items with a leading bold name | 650 (584 `N. **Name**:`, 48 `N. **Name.**`, 18 `N. **Name** text`) |
| ... of which outside `## 3. Business Rules` sections | 226 |
| Nested (indented) numbered bold items | 2 (`CAP-WT-task-worktrees`) |
| Column-0 numbered items without a bold name | 93 |
| Bullet `- **Name**:` items (not rules) | 320, 12 of them under Business Rules |
| Numbered items inside fences or blockquotes | 0 |
| Rules citing a check (`Check:` / `RULE-` / either, within the rule's own text) | 28 / 29 / 57 |

The draft's 654 rules and 33 check-citing rules do not reproduce under any stated definition; the proposal now uses
the counts above.

## Slugs under `ADR-capability-rule-ids`

- Length: min 3, median 17, p90 26, max 77 characters; 6 exceed 40.
- Names with code spans 17, slashes 2, parentheses 4, apostrophes or quotes 4; none non-ASCII, none digit-first,
  none empty.
- In-document collisions: one pair, `Identity` in `CAP-VIEW-repository-viewer` (sections 4.4 and 4.5).
- First-N-word schemes: N=2 gives 2 collision groups, N=3..5 one; the full name is never worse.
- Every slug is in `[a-z0-9-]`, safe as a pytest marker string argument and inside `[planned: …]`.

## Rename options (Planning question q1)

| Option | What a rename needs | Development cost | Historical citations |
| --- | --- | --- | --- |
| A. No rule alias | Update every citation in the same change (`rg` the old ID); `RULE-document-reference` reports the ones left in current documents, steering files and quick references, and contract marker collection (later proposal) rejects stale test markers. Bundle assets and source comments or docstrings are not checked | None beyond the checks already planned | Completed specs and materials keep an unresolvable fragment |
| B. Rule aliases in capability frontmatter (`rule_aliases`, old slug to current slug) | Add the old slug to the list; `devkit rules fix` rewrites prose citations | A new frontmatter field, its validation and collision rules, alias resolution in resolve, refs and the checks, and fix support | Keep resolving through the alias |
| C. Explicit anchors per rule | Nothing; the anchor survives the rename | 650 in-text edits plus a missing-anchor check | Keep resolving |

Decided: A (user, `answer-01.yaml`). C contradicts the decided direction (IDs derived from the rule name). A was recommended: it adds no surface, and the
checks catch stale citations in documents, quick references and test markers; a stale citation in a bundle asset or
a source comment stays silent until someone resolves it, as with B for any place the fix does not rewrite.

## Current reference handling

- `<CAP ID>#<slug>` is masked as ordinary code and creates no reference
  (`packages/devkit-docs/src/devkit_docs/features/documents/models/markdown.py:110`,
  `packages/devkit-docs/src/devkit_docs/features/documents/models/parse.py:43-44`).
- `devkit docs resolve 'CAP-DOCS-document-lookup#workspace'` fails with `DOCS_ID_UNRESOLVED`, exit 2.
- `RULE-document-reference` ignores fragments in ID-free files
  (`packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py:53`).
- Inbound references at this head: `CAP-DOCS-document-model` 147, `CAP-DOCS-document-lookup` 53,
  `CAP-GOV-spec-rules` 98.
