---
id: PLAN-docs-list-area-notice
spec: SPEC-docs-list-area-notice
---

# Technical Plan: `SPEC-docs-list-area-notice` Notice when devkit docs list --area matches no area

## 1. Constitution & Invariant Review

None. The change adds a `NOTICE`-level advisory returned under `notices`, as `ARCH-08-1-agent-output` prescribes for
a condition of a successful command; `--strict` does not count notices (section 6), so exit codes are unchanged.
`ADR-terminal-statuses-are-historical` keeps applying: the notice judges the selection with historical documents
included and never changes what is hidden.

## 2. Architecture Overview & Impact

- `devkit_docs.base.errors`: new `ListAreaNoMatchNotice(DocsError)`, code `DOCS_LIST_AREA_NO_MATCH`, level `NOTICE`,
  beside `ListStatusUnknownNotice`.
- `devkit_docs.features.documents.usecases.browse`: `ListDocumentsUseCase.execute` computes the documents every
  filter but `--area` keeps (historical included), filters them by area as before (case-insensitive substring of
  `Document.area`) and, when `area` is given and no candidate's area contains it, appends the notice after the
  status notice. The CLI adapter already prints and serializes `ListResult.notices` and applies `exit_on_warnings`,
  so it is unchanged.
- Helper reuse: the evidence feature's `_area_notices` is private to `devkit_docs.features.evidence`, and the
  `evidence` feature depends on `documents` (`.devkit/architecture.toml`), so `documents` importing it would need a
  new, cyclic feature edge. Moving it into `documents` would change the evidence feature outside this scope. A small
  `_area_notices` is written in `browse.py` instead, beside `_unknown_statuses`, with list-specific wording.

## 3. Component & Interface Design

```python
class ListAreaNoMatchNotice(DocsError):
    code = "DOCS_LIST_AREA_NO_MATCH"
    level = Level.NOTICE
```

Message: `--area <text>: no area of the selected documents contains this text; the filter was applied as given`;
`target_files=["--area"]`; `fix`: `Pass a text one of these areas contains: <a>, <b>` (distinct non-empty areas of
the pre-filter selection, sorted), or `No selected document has an area; drop --area` when there is none.

The code is owned by `CAP-DOCS-document-lookup` (section 3.4 new rule 5, section 4.5 error code table).

## 4. Error Handling & Edge Cases

- `--area ""` applies no filter (unchanged) and emits no notice.
- Other filters narrow the listed areas (spec AC-04); a selection without areas gets the drop-`--area` fix (AC-05).
- An area only historical documents carry matches: no notice, and `hidden` counts them.

## 5. Living Spec impact

- `CAP-DOCS-document-lookup`: section 3.1 rule 2 names the new notice; section 3.4 gains rule 5 Area without a
  match and the `--area` filter points to it; section 4.5 gains the `DOCS_LIST_AREA_NO_MATCH` row.
- Design, domain and operations: unaffected. The change adds one advisory to an existing command; it introduces no
  persisted format, identity, domain concept or operational procedure.

## 6. Verification & Test Plan

- `packages/devkit-docs/tests/integration/features/documents/test_cli_documents.py`: AC-01 to AC-05 through
  `CliRunner`, marked `contract("CAP-DOCS-document-lookup#area-without-a-match")`.
- `uv run ruff check packages/devkit-docs`, `uv run pyright packages/devkit-docs`.
- `uv run devkit rules check --ci --base 9e55b6da1`, `just test-affected --base 9e55b6da1`, `git diff --check`,
  `uv run devkit sync --check`.
- Before/after: `uv run devkit docs list --area WT` on this repository; before is the head 9e55b6da1 measured at
  the start of Development (the change not yet built), after is the final head.
