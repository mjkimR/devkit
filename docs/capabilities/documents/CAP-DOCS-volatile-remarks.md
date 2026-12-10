---
id: CAP-DOCS-volatile-remarks
title: Volatile Remarks
summary: "Defines the volatile remark store and devkit docs remarks add, list and renew: one id-less Markdown file per transient situational fact under a docs root's remarks/<area>/, outside the document index, with non-blocking signals and the docs-remarks hygiene extension."
area: documents
status: active
usecases: []
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/remarks/
created_at: 2026-12-09
---

# [CAP-DOCS-volatile-remarks] Volatile Remarks

## 1. Summary

A volatile remark records one transient situational fact about current behaviour, such as a caveat or an unverified
host, beside the Living Spec instead of inside it. Each remark is one id-less Markdown file under
`<docs-root>/remarks/<area>/`, which the document index leaves out (`CAP-DOCS-document-model#index-exclusions`).
`devkit docs remarks add` writes a remark with SHA-256 digests of the files it is anchored to, `list` shows remarks
with their signals, and `renew` records a re-verification. Signals (`drifted`, `target-settled`, `issue-closed`,
`unresolved`, `area-unknown`, `promotion-candidate`) are computed from the document index and the anchor files on
each read, never read Git and never block a command; the `docs-remarks` hygiene extension reports them as notices.
The area rollup use case's `with_remarks` option reads the same store (`CAP-DOCS-document-lookup#area-remarks`).

## 2. Scope & Boundary

- **In-Scope**: the remark store (location, identity, fields, anchor digests, reads and writes); the commands
  `devkit docs remarks add`, `list` and `renew`: arguments, options, text sentinels, JSON keys, exit codes and error
  codes; the remark signals; the `docs-remarks` hygiene extension.
- **Out-of-Scope** (Non-Goals):
  - Writing, moving or deleting Living Spec documents: the authoring developer (`ADR-archive-moves-by-author`).
  - Git reads: none; signals come from the document index and the anchor files only.
  - Viewer rendering of remarks: `ADR-viewer-reduction`.
  - The remark layer of the area rollup (the `with_remarks` option of `AreaRollupUseCase`):
    `CAP-DOCS-document-lookup#area-remarks`.
  - Namespace semantics (registration, default selection): `CAP-DOCS-namespaces`; this capability only applies them.
  - ID checks and rewrites of remark files. Scope Excluded: remark files are no documents and no quick references, so
    `RULE-document-reference` and the date- and number-based reference check of `RULE-id-convention` skip the remark
    stores, so no ID rule rewrites them; a remark's IDs surface only as its signals. `RULE-markdown-link` checks
    relative links in remark files as in every Markdown file and reports a broken one as not fixable; its fix never
    rewrites a file under a remark store; the change that breaks the link repairs it by hand.
  - Automatic resolution, a review-sheet scrub and an apply of edited remarks. Scope Excluded: no command resolves,
    scrubs or bulk-edits remarks; a remark changes only by an authored change of its file
    (`CAP-DOCS-volatile-remarks#authored-resolution`). No owner is assigned. When to Reconsider: when a scrub over
    many remarks is reported.

## 3. Business Rules & Policies

### 3.1 Store

1. **Remark admission**: a volatile remark MUST record a non-actionable situational fact about current behaviour: a
   caveat, an unverified host or environment, a diagnostic hint or a boundary warning. A fact with a next action
   belongs in feedback (`ADR-dismiss-untriggered-feedback`), a lasting limit of a rule in a `[partial]` rule
   (`CAP-DOCS-document-model#rule-markers`), an operating procedure in an operations document, and the
   adaptive-dev approach's mutable context in `.devkit/adaptive-dev.md` (`CAP-DLV-adaptive-development`).
2. **Remark location**: each remark MUST be one Markdown file at `<docs-root>/remarks/<area>/<remark-id>.md`, where
   `<docs-root>` is `docs/` or the docs root `docs/packages/<name>/` of a registered namespace and `<area>` is the
   lower-cased area, one safe path segment of letters, digits, `-`, `_` and `.` that is not `.` or `..`. Only `*.md`
   files other than `README.md` directly in an area directory are remark files, and the directory is the remark's
   only area statement.
3. **Remark docs root**: `add` MUST write under the docs root of the namespace `--namespace NAME` names, else of the
   one namespace holding every indexed document that carries the area, historical ones included, else `docs/`.
4. **Remark selection**: `list` and every other command taking an `AREA` MUST read the remarks of every selected
   namespace (`--namespace NAME`, `--all-namespaces`, else the current directory's, as
   `CAP-DOCS-document-lookup#area-rollup` selects), while `renew` and the hygiene extension MUST read the remarks of
   every remark docs root of the workspace.
5. **Remark identity**: a remark ID MUST be `<UTC timestamp YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>`, its file
   stem, with the hex part taken from a random token and the slug matching `[a-z0-9]+(-[a-z0-9]+)*`; its frontmatter
   MUST NOT declare `id` or `reconcile_id`. Slug uniqueness is only the add-time refusal of
   `CAP-DOCS-volatile-remarks#write-validation`: readers MUST accept two remarks of one area that share a slug (as
   after merging parallel worktrees).
6. **Remark fields**: the frontmatter MUST hold `kind` (`caveat`, `unverified`, `diagnostic` or `boundary`),
   `targets` (one or more document or rule IDs), `anchors` (zero or more `{path, digest}`), `renewals` (an integer,
   starting at `0`) and `created_at` (the UTC date of `add`), and MAY hold `valid_while` (one line), `tracked_by` (one
   document ID) and unknown extra keys, whose keys and values `renew` keeps; the body, starting right after the
   closing `---`, is the remark text, which `add` writes without trailing line breaks and ends with one LF.
7. **Anchor digests**: an anchor path, given workspace-relative or absolute and holding no control character, MUST
   name a regular file that, after resolving symbolic links, lies inside the workspace, outside `.git/` and
   `.devkit/transient/`, and is not named `.env` or `.env.*` (each compared case-insensitively); its digest MUST be
   `sha256:<hex>` of the file's content with each CRLF replaced by LF when the content decodes as UTF-8, else of its
   bytes.
8. **Remark writes**: only `add` and `renew` MUST write remark files, each through an atomic replace while holding the
   workspace lock `.devkit/transient/docs/remarks.lock` from validation to the last write. Remark commands MUST NOT
   delete a remark, write, move or delete a document, read Git or create a Git ref.

### 3.2 Commands

1. **Add**: WHEN `devkit docs remarks add AREA --kind KIND --target ID... --slug SLUG --body TEXT [--anchor PATH]...
   [--tracked-by ID] [--valid-while TEXT] [--namespace NAME]` runs and its inputs pass
   `CAP-DOCS-volatile-remarks#write-validation`, it MUST write one remark with `renewals: 0` and each anchor's current
   digest and print `[REMARK_ADDED: <remark-id> area= path=]`.
2. **Renew**: WHEN `devkit docs remarks renew REMARK-ID... [--dry-run]` runs and every named remark passes
   `CAP-DOCS-volatile-remarks#write-validation`, it MUST, for each named remark, replace its anchor digests with their
   current digests, add `1` to `renewals` (the count of re-verifications), write a handed-off `PROP-<slug>` in
   `targets` or `tracked_by` as its `SPEC-<slug>` (`CAP-DOCS-volatile-remarks#handed-off-proposal-ids`), rewrite the
   frontmatter in the field order `kind`, `targets`, `anchors`, `valid_while`, `tracked_by`, `renewals`,
   `created_at`, then the unknown keys, keep the body byte-identical and print
   `[REMARK_RENEWED: <remark-id> renewals= path=]`; under `--dry-run` it writes nothing and appends `dry_run=yes`.
3. **Write validation**: IF the area of an `add` is carried by no indexed document
   (`CAP-DOCS-document-lookup#unknown-area`), THEN it MUST write nothing and exit `2` with `DOCS_AREA_UNKNOWN`; IF an
   area is no safe path segment, a target or `tracked_by` ID resolves to no document or rule, an anchor fails
   `CAP-DOCS-volatile-remarks#anchor-digests`, a kind, slug or field is invalid, an `add` slug is already held by a
   remark of its area, an `add` body is empty or holds merge-conflict markers (as `CAP-DOCS-volatile-remarks#remark-reads`
   defines them), the `remarks/` or area directory an `add` writes into exists as a symbolic link, as a non-directory
   or under a name differing in case, or a `renew` ID names no valid remark, one held by more than one remark file, or
   one whose stored anchors or targets fail these checks, THEN the command MUST write nothing, for every named remark,
   and exit `2` with `REMARK_INPUT_INVALID` naming every failing input. Backticked IDs in the body are never validated
   at write; they surface only as the `unresolved` signal, and `renew` never requires the remark's area to be known.
4. **Remark reads**: IF a `*.md` file under `<docs-root>/remarks/` is no remark file by
   `CAP-DOCS-volatile-remarks#remark-location` (a `README.md` aside), has a stem off the remark ID grammar, does not
   parse, lacks a required field, declares `id` or `reconcile_id`, or holds merge-conflict markers (a line starting
   `<<<<<<< ` or `>>>>>>> `, with which a `=======` line also counts), THEN every reader
   MUST skip it with one `REMARK_INVALID` warning naming the file, and a write naming it MUST be refused with
   `REMARK_INPUT_INVALID`.
5. **List**: WHEN `devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL]` runs, it MUST print one
   `[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` per remark of the selected namespaces that
   matches `AREA`, `--kind` and `--signal`, ordered by area, then ID, or `[OK: remarks=0]` when none match; an
   `AREA` carried by neither a document nor a remark directory matches nothing and is no error.

### 3.3 Signals

1. **Remark signals**: evaluating a remark MUST compute, from the document index and the anchor files only:
   `drifted` when an anchor's current digest differs from its recorded digest or the file is missing;
   `target-settled` when a target document, or the document of a target rule, is historical
   (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`, which covers a
   superseded decision); `issue-closed` when the `tracked_by` document is historical; `unresolved` when a target,
   `tracked_by` or backticked body ID resolves to no document or rule; `area-unknown` when no indexed document,
   historical ones included, carries the remark directory's area; and `promotion-candidate` when the remark was
   renewed `3` or more times (a provisional threshold). Signals are listed in that order, comma-joined, `-` when
   none.
2. **Handed-off proposal IDs**: a `PROP-<slug>` in a remark's `targets`, `tracked_by` or body whose proposal was
   handed off MUST resolve, when read, to the only `SPEC-<slug>` by the same mapping `RULE-document-reference` applies.
3. **Signals never block**: signals MUST NOT change any exit code, also under `--strict`, and MUST NOT modify, move or
   delete a remark.
4. **Authored resolution**: a remark's body, its fields other than anchor digests, `renewals` and the `SPEC-<slug>`
   form `renew` writes for a handed-off `PROP-<slug>`, its location and its deletion (which resolves it) MUST change
   only by an authored change of its file committed by its author; among devkit commands only
   `devkit docs remarks` writes remark files.
5. **Remark hygiene**: devkit-docs MUST register the `devkit.hygiene` extension `docs-remarks`
   (`CAP-GOV-evaluation-lifecycle`), which reports one `REMARK_SIGNAL` notice per signal of every remark, its `[FIX]`
   specific to the signal, and one `REMARK_INVALID` warning per invalid remark file; `REMARK_SIGNAL` notices come
   from this extension only, while `list` and the area rollup's `with_remarks` option show signals in their rows.

## 4. Interfaces & Data Contracts

### 4.1 Usage

```text
devkit docs remarks add AREA --kind KIND --target ID... --slug SLUG --body TEXT [--anchor PATH]... [--tracked-by ID] [--valid-while TEXT] [--namespace NAME] [--format text|json]
devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL] [--namespace NAME | --all-namespaces] [--format text|json]
devkit docs remarks renew REMARK-ID... [--dry-run] [--format text|json]
```

Every command also takes `-w/--workspace-root` and devkit's output options (`-q`, `-v`, `--strict`); paths in the
output are workspace-relative.

A remark file, `docs/remarks/documents/20261209T101500Z-3fa9c2d1-lookup-cache-caveat.md` (non-normative example):

```markdown
---
kind: caveat
targets:
  - CAP-DOCS-document-lookup#area-rollup
anchors:
  - path: packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py
    digest: sha256:9f2c4e1a7b3d5f60c8e2a4b6d8f01325476a8c9e0b1d2f3a4c5e6f708192a3b4
valid_while: the rollup reads the index without a parse memo
renewals: 0
created_at: 2026-12-09
---
On a workspace without a parse memo, the area rollup re-parses every document on each call.
```

### 4.2 Text Output

```text
[REMARK_ADDED: 20261209T101500Z-3fa9c2d1-lookup-cache-caveat area=documents path=docs/remarks/documents/20261209T101500Z-3fa9c2d1-lookup-cache-caveat.md]
[REMARK: 20261209T101500Z-3fa9c2d1-lookup-cache-caveat area=documents kind=caveat targets=CAP-DOCS-document-lookup#area-rollup signals=drifted renewals=0 path=docs/remarks/documents/20261209T101500Z-3fa9c2d1-lookup-cache-caveat.md]
[OK: remarks=0]
[REMARK_RENEWED: 20261209T101500Z-3fa9c2d1-lookup-cache-caveat renewals=1 path=docs/remarks/documents/20261209T101500Z-3fa9c2d1-lookup-cache-caveat.md]
```

`add` prints `[REMARK_ADDED: <remark-id> area= path=]`; `list` prints
`[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` per remark, `targets` comma-joined and
`signals` comma-joined in the order of `CAP-DOCS-volatile-remarks#remark-signals` (`-` when none), or
`[OK: remarks=0]`; `renew` prints `[REMARK_RENEWED: <remark-id> renewals= path=]` per remark, in argument order, with
`dry_run=yes` appended under `--dry-run`. Values follow devkit's sentinel conventions.

### 4.3 JSON Keys (`--format json`)

| Command | Keys |
| --- | --- |
| `add` | `id`, `area`, `path`, `notices` |
| `list` | `remarks` (records: `id`, `area`, `kind`, `targets`, `anchors` (`path`, `digest`), `signals`, `renewals`, `valid_while`, `tracked_by`, `path`; `valid_while` and `tracked_by` are `null` when absent), `notices` |
| `renew` | `remarks` (records: `id`, `renewals`, `path`, `dry_run`), `notices` |

### 4.4 Exit Codes

`0` success; `1` for warnings under `--strict`; `2` for `DOCS_AREA_UNKNOWN`, `REMARK_INPUT_INVALID` and argument
errors. Signals never change the exit code (`CAP-DOCS-volatile-remarks#signals-never-block`).

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `REMARK_INPUT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.remarks.models.errors.RemarkInputInvalidError` | `add`, `renew`: an input fails `CAP-DOCS-volatile-remarks#write-validation`, or a write names an invalid remark file; the message names every failing input and nothing is written. |
| `REMARK_INVALID` | `WARNING` | `devkit_docs.features.remarks.models.errors.RemarkInvalidWarning` | Every reader: a `*.md` file under a remark directory is skipped by `CAP-DOCS-volatile-remarks#remark-reads`; the detail names the file. The exit code is that of any other warning (4.4). |
| `REMARK_SIGNAL` | `NOTICE` | `devkit_docs.features.remarks.models.errors.RemarkSignalNotice` | The `docs-remarks` hygiene extension: one per signal of a remark (`CAP-DOCS-volatile-remarks#remark-hygiene`). `[FIX]` is specific to the signal: renew the remark after re-verifying it, delete or edit its file, or, for `area-unknown`, move the file into the area directory its targets now carry. The exit code is unchanged, also under `--strict`. |
| `DOCS_AREA_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.AreaUnknownError` | `add`: no indexed document carries the area (`CAP-DOCS-document-lookup#unknown-area`); `[FIX]` lists the areas documents carry. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | An unknown `--namespace`, or `--namespace` combined with `--all-namespaces`. |
