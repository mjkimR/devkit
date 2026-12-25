---
id: ADR-volatile-remark-store
title: Volatile remark store outside the document index
summary: Keeps each volatile remark as one id-less file under <docs-root>/remarks/<area>/, outside the document index, edited by its author and, among devkit commands, written only by devkit docs remarks, with drift from recorded anchor content digests.
proposal: SPEC-volatile-remarks-store
supersedes: [ADR-area-rollup]
status: accepted
created_at: 2026-12-09
---

# [ADR-volatile-remark-store] Volatile remark store outside the document index

Superseded in part by `ADR-cli-leaf-pruning`: the clause that the area rollup reads remarks only under `--with-remarks`; it reads them only under the `with_remarks` option of `AreaRollupUseCase`.

## 1. Context & Problem Statement

Transient situational facts (unverified hosts, temporary caveats, diagnostic hints, boundary warnings) have no home in
SDD workspaces: feedback holds actionable items and dismisses untriggered ones (`ADR-dismiss-untriggered-feedback`),
a `[partial]` rule states a lasting limit (`ADR-rule-markers`), and `.devkit/adaptive-dev.md` serves only the
adaptive-dev approach (`CAP-DLV-adaptive-development`). Such facts already land in feedback, materials and
`reconcile.md` text (`MAT-volatile-remarks-store-evidence` section 2). A shared per-area file would conflict across
parallel `dev-*` worktrees, and notes inside capability files pollute contract diffs. No `devkit docs` command writes
a file today, and `ADR-archive-moves-by-author` rests on the Living Spec registry being read-only.

## 2. Decision Drivers

- Parallel branches add or edit remarks without merge conflicts and without touching Living Spec documents.
- Stale signals are deterministic, cheap and independent of commit history (shallow clones).
- Living Spec documents stay read-only for `devkit docs`; nothing is deleted or rewritten silently.
- devkit-docs stays workflow-neutral, with no dependency on devkit-spec.

## 3. Considered Options

- **A. One id-less file per remark under `<docs-root>/remarks/<area>/`, excluded from the index, edited by its author
  and, among devkit commands, written only by `devkit docs remarks`, drift from recorded anchor digests** (selected).
- **B. As A, with drift from `git diff <verified_at>..HEAD -- <anchors>`**: needs Git reads, a time budget, a partial
  result and a shallow-clone fallback, and stores a commit SHA per remark.
- **C. As A, under a separate top-level `devkit remarks` command group**: a second command root for one document
  system.
- **D. One committed status file per area**: recurring merge conflicts in hot areas.
- **E. Append-only event files per remark folded into a state**: no observed conflict on concurrent edits of one
  remark justifies the fold.

## 4. Decision Outcome

Chosen option: A, because it meets the conflict-free and history-free drivers with the least machinery and keeps every
Living Spec document read-only.

- Each remark is one id-less Markdown file at `<docs-root>/remarks/<area>/<remark-id>.md`. → `CAP-DOCS-volatile-remarks#remark-location`, `CAP-DOCS-volatile-remarks#remark-identity` (MUST)
- Remark files are never documents. → `CAP-DOCS-document-model#index-exclusions` (MUST)
- Only `devkit docs remarks add` and `renew` write remark files, and a remark is resolved by an authored deletion of its file. → `CAP-DOCS-volatile-remarks#remark-writes`, `CAP-DOCS-volatile-remarks#authored-resolution` (MUST)
- Drift compares recorded anchor digests (CRLF normalized for text) with current file content; no Git read. → `CAP-DOCS-volatile-remarks#remark-signals` (MUST)
- Signals never block and never change a remark. → `CAP-DOCS-volatile-remarks#signals-never-block` (MUST)
- The area rollup reads remarks only under `--with-remarks`. → `CAP-DOCS-document-lookup#area-remarks` (MUST)

- `area --with-remarks` reads the store through `devkit_docs.features.remarks`, a new edge from `devkit_docs.features.evidence`. The no-new-edge driver of `ADR-area-rollup` no longer holds for this layer: remark parsing, validation and signals have one owner, and reading remark files inside `evidence` would make a second reader of the remark format, so the edge replaces a duplicated reader.

Supersedes in part `ADR-area-rollup`: the clause placing the rollup in `devkit_docs.features.evidence` with no new feature edge; `area --with-remarks` adds the edge from `evidence` to `remarks`.

`ADR-archive-moves-by-author` keeps its decision: the Living Spec registry stays read-only, and the remark store is not
part of it.

## 5. Consequences

- Positive: remarks travel with code changes on any branch; drift works in shallow clones; no Git cost on
  `devkit docs area`.
- Negative: an uncommitted edit of an anchor file reports drift; `evidence` gains a feature edge; renaming an anchor file reports it missing until the
  remark is updated; `devkit docs` gains its first write commands.
- Follow-up: a review-sheet scrub and an `apply` command are deferred until a scrub over many remarks is reported.

## 6. Confirmation

Contract tests on the remark sentinels and JSON keys; a test that the index ignores files under
`remarks/`; a digest test with CRLF and LF copies of one text file; `RULE-architecture` for the `remarks` feature and its edges; the restating rules of Decision Outcome.
