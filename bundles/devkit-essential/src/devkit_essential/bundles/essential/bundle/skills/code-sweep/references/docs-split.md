# Docs split checklist

Find documents that mix domains; keep a cohesive document whole however long it is. Length alone never justifies a
split.

## 1. Find

Scan long documents and documents whose table of contents reads as an unrelated list. Test each candidate at section
level against both signal lists.

Split signals:

- Sections fall in different documentation modes: a tutorial holding long explanation, a reference holding
  procedures, a how-to turning into design rationale.
- Sections serve different audiences: user, operator, contributor or agent.
- Sections change at different rates, such as a stable concept next to a volatile runbook.
- Sections map to different code owners or modules.
- Readers reach a section directly: it is a link target elsewhere, or people ask for just that part.

Keep-together signals:

- One mode and one reader goal.
- Steps that run in sequence, where a split forces the reader to jump.
- Sections that cross-reference each other heavily.
- A split would leave stubs or files that are mostly links.
- The length comes from one subject's depth, not from mixed subjects.

Before a move:

- Before proposing a move, search tests and contract markers with `rg` or an available equivalent for the
  affected wording, headings, counts and paths. Inspect each match in context.
  - Name each affected check and its constraint in the proposal. Preserve the constraint or raise the conflict
    in the decision round. A match authorizes no test edit.
  - If evidence is unavailable, record the gap and withhold any preservation claim.

## 2. Dispositions

- Present every split as a decision with the proposed cut, the signal behind it, and the new file names and
  locations.
- Report a long, cohesive document as reviewed and kept, with the keep signal that applies.
- Propose defer for a document that needs a full restructure, or a split whose new home belongs to another
  repository.

## 3. Guards

- Propose a split only with at least one split signal and no stronger keep signal; when the signals conflict, keep
  the document together and report why.
- Prefer extracting the one section that does not belong over restructuring the whole document.
- Never propose empty scaffolding files for symmetry, or a split by heading or line count.
- Follow the repository's documentation rules: where a root guide puts subtree detail in that directory's
  `README.md`, propose moving content there, not into a new file.

## 4. Evidence an agreed split records

- Every inbound link and anchor to the moved content updated (`rg` the old path and heading slug).
- A one-line pointer in the source document where the content left, not a stub section.
- No new file that is a stub or only links.
- Index files (README tables, documentation indexes) listing the new file.
