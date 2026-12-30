---
id: CAP-TRACE-code-entrypoints
title: Code Entrypoints
summary: "Defines code entrypoints, their liveness and reverse lookup, and derivation from spec bundles with managed outputs excluded using installation ownership."
area: traceability
status: active
usecases:
  - UC-keep-the-living-spec-consistent
  - UC-run-parallel-work-safely
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/entrypoints/
  - packages/devkit-development/src/devkit_spec/features/entrypoints/cli/commands.py
  - packages/devkit-docs/src/devkit_docs/features/governance/usecases/code_entrypoints.py
created_at: 2026-10-13
---

# [CAP-TRACE-code-entrypoints] Code Entrypoints

## 1. Summary

Capabilities, use cases and formal DESIGN documents MAY declare `entrypoints` in their frontmatter: the files and directories where their
implementation starts. An entrypoint is an anchor for finding code from a document and documents from code. devkit-docs owns
the path contract (`devkit_docs.utils.paths` and `devkit_docs.features.governance.services.entrypoint_paths`), keeps the declarations alive
(`RULE-code-entrypoints`) and finds documents by path (`devkit docs list --file`, `CAP-DOCS-document-lookup`)
(`ADR-document-system`). devkit-development proposes declarations from the spec bundles that already name both sides
(`devkit spec entrypoints derive`); `devkit_spec.features.entrypoints` implements that derivation. A rule of a
capability or invariant document MAY also name the files that build it on an indented `Entrypoints:` line, read under
the same path contract (files only) by `devkit docs show` (`CAP-DOCS-contract-evidence`).

The docs drift area of the `kit-code-sweep` skill (`CAP-DLV-maintenance-sweep`) consumes entrypoints only to locate
evidence. Changed paths, document age and passing path checks establish neither semantic drift nor consistency;
path-based stale-document hints remain outside this capability.

## 2. Scope & Boundary

- **In-Scope**: the path contract, which documents carry `entrypoints`, the rule, the reverse query, derivation from
  spec bundles, review before apply, and writing chosen declarations.
- **Out-of-Scope** (Non-Goals):
  - A complete list of the implementation, or proof that the code implements the document. Scope Excluded: an
    entrypoint is where reading starts; coverage and correctness are for tests and review.
  - Glob patterns. Scope Excluded: paths are literal, so a declaration is checkable and a reverse query is exact.
  - Judging the relevance of derived pairs. Scope Excluded: derivation joins declarations mechanically; the
    `spec-entrypoints` skill holds the review (`CAP-HARN-agent-guidance`).
  - Automatic repair of dead entrypoints. Scope Excluded: the rule never guesses whether code moved or the
    declaration is obsolete.
  - Rule-level entrypoints in the reverse query and the rule. Scope Excluded: `devkit docs list --file` and
    `RULE-code-entrypoints` cover frontmatter `entrypoints` only; `devkit docs show` reports a bad rule-level path as
    the warning `RULE_ENTRYPOINT_INVALID` (`CAP-DOCS-contract-evidence`).

## 3. Business Rules & Policies

### 3.1 Path Contract

```yaml
entrypoints:
  - src/example/engine.py
  - src/example/cli/
```

1. The field is a list of strings; it MAY be omitted or empty.
2. Each path is relative to the workspace root and written with `/`, whatever directory the document is in
   (documents under `docs/packages/<name>/` too; never package-relative). `./` and a trailing `/` are normalized away;
   `.` is the whole workspace. Files and directories are both allowed.
3. A path MUST NOT be empty, absolute, contain a `..` segment, a backslash, a colon (drive), a glob character (`*`,
   `?`, `[`, `]`), NUL or a line break. Where a command takes a path argument under this contract, a violation fails
   with `DOCS_ENTRYPOINTS_PATH_INVALID`.
4. Paths compare by whole segments, case-sensitively: `src/a` covers `src/a/b.py`, not `src/ab`.
5. **Entrypoint-bearing paths**: The entrypoint-bearing documents MUST be the Markdown files whose logical path
   (`CAP-DOCS-document-model#logical-path`) lies under `behavior/capabilities/` or `behavior/usecases/` of a docs root (`docs/` or a
   namespace's `docs/packages/<name>/`, `CAP-DOCS-namespaces`), and design bundle anchors whose logical path is
   `system/designs/<area>/DESIGN-<slug>/design.md` (`ADR-area-scoped-design-bundles`). Role README, bundle support and
   artifact paths MUST NOT qualify. DOMAIN and OPS reject entrypoints.

The same contract governs the code paths of the work-scope registry (`CAP-COLL-work-scope-registry`) and the
rule-level `Entrypoints:` line of a rule of a capability or invariant document, whose paths MUST name files, never
directories (`CAP-DOCS-contract-evidence` section 3.5).

### 3.2 `RULE-code-entrypoints`

Phase `linter`, severity `error`, not fixable (`CAP-GOV-spec-rules`).

1. For each targeted capability, use case or canonical DESIGN document that declares `entrypoints`: the field MUST be a list of strings, each a
   valid path (section 3.1), each an existing file or directory inside the workspace with symbolic links resolved (a
   link pointing outside counts as missing: "Dead code entrypoint").
2. `check --staged` and `--ci` resolve paths in the snapshot's tree, where an empty directory does not exist.
3. It reports in the documents the run targets and, in a snapshot run, also in every current document that declares
   a path the diff deletes (read from devkit's `ctx.snapshot`), so deleting code without touching the document that
   declares it fails the commit gate and CI.
4. Remediation: restore the code, point the declaration at where the code moved, or remove an obsolete declaration;
   `devkit spec entrypoints derive --spec <bundle>` proposes paths.
5. **Planned entrypoints**: WHILE a document has `status: planned`, `RULE-code-entrypoints` MUST NOT report an
   `entrypoints` path for not existing, nor for being deleted by a snapshot diff; the list, string and path-contract
   checks (section 3.1) still apply, and a retired document keeps every check (`ADR-living-spec-lifecycle-status`).

### 3.3 Reverse Query

`devkit docs list [capability|usecase|design] --file <path>` lists the documents whose `entrypoints` equal the path, lie under
it, or are a directory containing it (`CAP-DOCS-document-lookup`). The path need not exist, so a deleted file still
finds its documents; it MUST follow the path contract (`DOCS_ENTRYPOINTS_PATH_INVALID`).

Every retired entrypoint-bearing document remains subject to liveness checks
(`CAP-TRACE-code-entrypoints#planned-entrypoints`). Historical coordinates belong in prose with a source commit. Paths identify where to read and
do not prove semantic correctness or a public adapter boundary.

### 3.4 Derivation Inputs

A spec bundle already declares both sides of a link: `tasks.md` names the code each task may touch on its `_Boundary`
lines, and `reconcile.md` names the Living Spec documents the change reconciled. `devkit spec entrypoints derive`
joins them.

1. **Code side**: Derivation MUST read `_Boundary` lines only before the first active column-zero
   `## Wave handoffs` heading, or through EOF when the heading is absent. The shared Markdown scanner
   (`devkit_agt.features.rules.scan`) excludes frontmatter, fenced and indented code, and HTML comments.
   A boundary belongs to the preceding checklist item, numbered from 1 in scanner order (task 0 before the
   first item). Handoff entries and quoted boundaries in the journal supply no tasks or candidates.
   - The label may carry bold or italic markers and the line may be a list item. Join deeper continuation
     lines with a space until a blank line, list item, boundary label, scanner-excluded line or line at the
     label's indentation or shallower (`SPEC-boundary-continuation-lines`).
   - In a sequential task list, remove parenthetical notes before splitting on commas. Strip backticks and
     wrapping bold markers from each entry.
   - When the prefix opts into the wave grammar in `CAP-DLV-spec-bundles` §4.6, split on commas outside
     backticked paths and parenthetical notes. For example, `src/(web)/a,b` enclosed in backticks is one
     literal path. A note following whitespace can record `(scope extension: <reason>)` against the preceding
     path and its checklist ordinal. The wave check owns graph and handoff-tail validation.
2. **Skipped entries** (`kind=boundary`): `not-a-path` (empty, `N/A`, `none`), `invalid-path` (section 3.1, globs
   included), `excluded-tree` (`.`, `docs/...`, `specs/...`) and `managed-output`
   (`CAP-TRACE-code-entrypoints#managed-outputs`).
3. **Candidates**: each path counts once per bundle, with the first task naming it. A candidate under another
   candidate of the same bundle is folded into the shortest such ancestor (`folded_into`).
4. **Reconcile document side**: Every `reconcile.md` target (the shape `RULE-reconcile-contract` checks: `targets` of
   `file` and `resolution`) MUST be a document unless its resolution is `waived` or it is not entrypoint-bearing.
   - Derivation MUST map a historical target to its grouped path and compare the grouped archive counterpart.
     Ignore files at previous locations when deriving the owner. An apply operation checks its root before writing.
     Bind a unique eligible document. Report competing files as `conflicting-documents` for manual repair.
     Keep the suffix below the kind, adding or removing only the docs-root `_archive/` segment for a counterpart
     (`ADR-purpose-grouped-docs`).
   - A target or counterpart that is not an indexed document MUST be skipped as `missing-doc` (no such file) or
     `not-a-document`. `not-a-document` covers an existing file without an ID, with malformed frontmatter, a
     `README.md` or a template.
   - Eligibility MUST come from the docs core's `entrypoint_bearing` policy on the logical path. A design bundle's
     `design.md` anchor participates. DOMAIN/OPS, README, bundle support and artifact paths MUST be skipped as
     `not-entrypoint-bearing`.
   - Each bound document MUST count once per bundle, even when the bundle lists both its legacy and its archived
     path.
   - Completed bundles MUST NOT be rewritten.
5. **Pairs**: every document is paired with every candidate. `state` is `declared` when an existing entrypoint equals
   the path or is a directory containing it, else `new`; `exists` tells whether the path is in the working tree.
6. **Managed outputs**: derivation MUST skip `.devkit/managed`, every descendant and `.devkit/installation.json`,
   even without an installation receipt. With a receipt, it MUST also skip exact paths owned by its `files` map
   and directories having owned descendants whose current files and symlinks are all managed. Mixed directories,
   authored host files, ignored authored code and project-owned `seeded` paths remain eligible. It MUST NOT traverse
   an unowned directory symlink to infer ownership. The typed receipt reader raises `RECEIPT_INVALID` for a
   malformed present receipt. This exclusion applies to derivation only: shared `classify_boundary` and work-scope
   collection retain generated write paths. Tests: `packages/devkit-development/tests/integration/features/entrypoints/test_managed_outputs.py`.

The reusable `devkit_spec.features.entrypoints.repositories.bundle.parse_targets(text, relative)` function parses reconciliation text
without reading files. Both disk bundle loading and committed worker-record inspection use it. It returns targets
in source order, defaults an absent file or non-string resolution to an empty string, and treats an absent or falsy
`targets` value as empty. Malformed frontmatter, a truthy non-list `targets`, or an entry without a string-valued
file field (when present) raises `EntrypointsInputInvalidError` with code `SPEC_ENTRYPOINTS_INPUT_INVALID` and the
supplied `relative` diagnostic path. It does not normalize paths or change the reconciliation grammar.

### 3.5 Derivation Scope and Filters

1. **`--spec <dir>`** derives one bundle (the directory relative to the workspace root, or absolute, inside the
   workspace). A missing `tasks.md` or `reconcile.md` fails with `SPEC_ENTRYPOINTS_INPUT_MISSING`; an unreadable one,
   or a `reconcile.md` without frontmatter or with malformed `targets`, with `SPEC_ENTRYPOINTS_INPUT_INVALID`.
   `spec.md` is optional and labels the bundle with its ID (the directory name without one).
2. **`--all`** derives every bundle whose `specs/<YYYY-MM>/<bundle>/spec.md` status is in `--status` (default
   `completed,in-progress`, comma-separated, case-insensitive), in spec ID order. Bundles come from the document index:
   a `spec.md` with malformed frontmatter is a `DOCS_DOCUMENT_INVALID` warning and its bundle is left out. A bundle
   without inputs is skipped (`kind=bundle`, `input-missing` or `invalid-input`). Pairs are merged by (document,
   path): folded pairs are left out, each merged pair carries `count` (the number of specs that produced it) and
   `specs`, and pairs below `--min-count` (default `1`) are dropped.
3. **`--code <path>`** (repeatable) keeps only candidates equal to or under a path: the review's selection.
   A managed-output `--code` selector MUST fail with `SPEC_ENTRYPOINTS_CODE_UNMATCHED` before target lookup,
   directory-existence validation or apply; it cannot synthesize an excluded path from a retained ancestor.
   Other `--code` paths ending with `/` require an existing workspace directory; candidate pairs under that directory
   are folded into a single directory pair, which `--apply` records with a trailing `/`.
   - A `--code` path that equals a folded candidate of a document unfolds it, so `--apply` can write it.
   - A `--code` path that contains no candidate of a document but lies under one becomes a candidate of that
     document: a doorway file under a directory `_Boundary`. It takes the `spec` and `task` (or `count` and
     `specs`) of the nearest such candidate; its `state` and `exists` follow
     `CAP-TRACE-code-entrypoints#pairs`.
   - When a `--code` path then equals, contains and lies under no candidate (of the `--target` documents with
     `--apply`), the run is refused with `SPEC_ENTRYPOINTS_CODE_UNMATCHED` before anything is written, listing every
     such value. It is a refusal, not a notice, as `--target` and a trailing-`/` code are: a notice would exit `0`
     and let `--apply` write the other selections of a run with one mistyped path.
4. **`--exclude <path>`** (repeatable) drops candidates equal to or under a path (hub files every bundle touches) and
   reports each as `reason=excluded` (`kind=boundary`).
5. `--code` and `--exclude` values follow the path contract (`DOCS_ENTRYPOINTS_PATH_INVALID`).

### 3.6 Apply

1. Nothing MUST be written without `--apply`.
2. With `--apply`, for each document (only those named by `--target`: an ID, an alias, which resolves to its canonical
   document (`CAP-DOCS-document-model#declaration-across-contracts`), or a workspace-relative path; the document MUST
   be among the derived documents before `--code`/`--exclude`, else `SPEC_ENTRYPOINTS_TARGET_UNKNOWN`), the `new`
   pairs whose path exists and is not folded are appended to the document's `entrypoints`: directories with a
   trailing `/`, sorted, after the existing entries.
3. An addition that an existing entry or another addition already covers is dropped, so one apply never lists a
   directory and files inside it.
4. Folded and missing paths are reported as `kind=apply` with `reason=folded` or `missing-path`.
5. Only the `entrypoints` block of the frontmatter is rewritten: in place (every line of the old value, including a
   zero-indented sequence, a multi-line flow list and blank or comment lines between its items; blank and comment
   lines after its last item stay) wherever the key stands in the header, else before `created_at`, else at the end
   of the header. Every other byte, the
   line endings included, MUST be kept, and the file is replaced atomically (its mode preserved).
6. A rerun MUST write nothing (every written path is then `declared`).
7. A document that cannot be read or written, is a symbolic link or lies in a directory that resolves outside the
   workspace (documents are never written through a link), or whose `entrypoints` is present but not a list of
   strings (a scalar, a mapping, an item that is not a string), is left unchanged and fails with `SPEC_ENTRYPOINTS_APPLY_FAILED` after
   the result, which lists the documents that were written; the others are still written.

### 3.7 Review Before Apply

A bundle that touched a capability only for wording still pairs it with every path its tasks named. The
`spec-entrypoints` skill holds the review: drop documents touched only for metadata, keep CAP/UC directory candidates only
for documents that own the package, exclude hub files, then apply per document with `--target` and `--code`. Inside
`spec-sync` it runs on the current bundle; as a backfill it runs over `--all` with a `--min-count` threshold.
For CAP/UC select 1–3 implementation doorways; for DESIGN choose useful mechanism anchors, including a helper,
model or schema when it is the subject's reading start. A DESIGN directory may bound the described mechanism;
exclude unrelated shared directories. Core eligibility and path/liveness semantics stay in
§§3.1–3.3. Record meaningful rejected
candidates and explicit ineligible-kind skips; do not manufacture source anchors for DOMAIN/OPS.

## 4. Interfaces & Data Contracts

### 4.1 Command

```text
devkit spec entrypoints derive (--spec <dir> | --all [--status <csv>] [--min-count <n>])
    [--code <path>]... [--exclude <path>]... [--apply [--target <id|path>]...] [-w <root>] [--format json]
```

Option conflicts fail with devkit's `ARGUMENT_INVALID`: `--spec` with `--all` or neither; `--status` or
`--min-count` with `--spec`; `--min-count` below `1`; `--target` without `--apply`; a `--spec` outside the workspace.

### 4.2 Text Output

```text
[CANDIDATES: CAP-CORE-engine path=docs/behavior/capabilities/core/CAP-CORE-engine.md new=src/engine missing=- folded=src/engine/parse.py declared=-]
[SKIPPED_COUNT: not-a-path kind=boundary count=1]
[SKIPPED_COUNT: not-entrypoint-bearing kind=target count=1]
[APPLIED: CAP-CORE-engine path=docs/behavior/capabilities/core/CAP-CORE-engine.md added=src/engine/]
[PAGE: total=1 offset=0 limit=20 count=1 next=-]
[SUMMARY: pairs=2 new=1 missing=0 folded=1 declared=0 skipped=2 applied=1]
```

- `[CANDIDATES: <doc-id> path= new= missing= folded= declared=]` per document, in document path order: its
  candidate paths by state, comma-separated in code order (`-` for none). `new`: not declared and present in the
  working tree; `missing`: not declared and absent; `folded`: covered by a same-bundle ancestor candidate; `declared`:
  covered by an existing entrypoint. With `--all` each path carries its spec count, `src/engine(2)`. One line per
  document keeps the review per document, as `--apply --target` applies it; `--format json` lists every pair with
  its `spec` and `task` (or `count` and `specs`) and `folded_into`.
- `[SKIPPED_COUNT: <reason> kind= count=]` per kind and reason of the inputs or candidates left out. With
  `--skipped` instead one `[SKIPPED: <value> kind= spec= task= reason=]` per item; `spec=` and `task=` only when
  known. JSON `skipped` holds `{kind, reason, count}` entries, or the items with `--skipped`. A skipped input is left
  out of the derivation, unlike `scope`'s `[UNRESOLVED]`, which counts an input as an unknown overlap.
  Shared input reason names include `not-a-path`. The derivation-only `managed-output` exclusion does not shrink
  work scopes.
- `[APPLIED: <doc-id> path= added=]` per document written (`added` comma-separated).
- `[PAGE: total= offset= limit= count= next=]` over the documents, then `[NEXT_CMD: uv run devkit spec entrypoints
  derive ... --offset <next>]` when more follow; `--limit` (default `20`, `0` for all) and `--offset` page the
  `[CANDIDATES]` lines and JSON `pairs` (JSON adds `page`). Paging never limits what `--apply` writes.
- `[SUMMARY: pairs= new= missing= folded= declared= skipped= applied=]` last, over every pair: `new`, `missing` and
  `folded` count the not-declared pairs as the `[CANDIDATES]` groups do.

| `kind` | Reasons |
| --- | --- |
| `boundary` | `not-a-path`, `invalid-path`, `excluded-tree`, `managed-output`, `excluded` |
| `target` | `waived`, `not-entrypoint-bearing`, `missing-doc`, `not-a-document` |
| `bundle` | `input-missing`, `invalid-input` |
| `apply` | `folded`, `missing-path` |

### 4.3 JSON Keys

One object: `pairs` (`doc`, `doc_path`, `code`, then `spec`, `task`, `folded_into`, or `count` and `specs` with
`--all`, then `state`, `exists`), `skipped` (`kind`, `value`, `spec`, `task`, `reason`), `applied` (`doc`,
`doc_path`, `added`), `summary` (`pairs`, `new`, `declared`, `skipped`, `applied`), `errors` and `notices`. Files that
could not be indexed are `DOCS_DOCUMENT_INVALID` warnings under `notices`.

### 4.4 Exit Codes

`0` success (pairs or none); `2` an error (input, target, path, unmatched code, apply or argument). Warnings exit `0` (`1` under
`--strict`).

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_ENTRYPOINTS_INPUT_MISSING` | `ERROR` (`INPUT_ERROR`) | `EntrypointsInputMissingError` | `--spec`: the bundle has no `tasks.md` or `reconcile.md`. |
| `SPEC_ENTRYPOINTS_INPUT_INVALID` | `ERROR` (`INPUT_ERROR`) | `EntrypointsInputInvalidError` | `--spec`: `tasks.md` or `reconcile.md` cannot be read, or `reconcile.md` has no frontmatter or malformed `targets`. |
| `DOCS_ENTRYPOINTS_PATH_INVALID` | `ERROR` (`INPUT_ERROR`) | `EntrypointsPathError` | A `--code` or `--exclude` path, or a `devkit docs list --file` path, breaks the path contract. |
| `SPEC_ENTRYPOINTS_TARGET_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `EntrypointsTargetError` | A `--target` ID or alias names no document, or the document or path is not among the derived documents. |
| `SPEC_ENTRYPOINTS_CODE_UNMATCHED` | `ERROR` (`INPUT_ERROR`) | `EntrypointsCodeUnmatchedError` | A `--code` path is a managed output or equals, contains and lies under no candidate of the derived documents (of the `--target` documents with `--apply`); `[TARGET]` lists them and nothing is written. |
| `RECEIPT_INVALID` | `ERROR` (`MAINTENANCE`) | `devkit_dist.base.errors.ReceiptError` | The present installation receipt is unreadable or violates its schema; derivation retains the typed reader's remediation. |
| `SPEC_ENTRYPOINTS_APPLY_FAILED` | `ERROR` (`MAINTENANCE`) | `EntrypointsApplyError` | `--apply` could not read or write some documents, or their `entrypoints` is not a list of strings; `[TARGET]` lists them, the documents listed as applied were written. |
| `DOCS_ID_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateIdError` | A `--target` ID is declared by several documents, or no document has it as its ID and several declare it as an alias. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `DocumentInvalidWarning` | A file could not be indexed; a malformed `spec.md` leaves its bundle out of `--all`. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | An option conflict (section 4.1). |

### 4.6 Library

The path contract lives in devkit-docs: `normalize`, `covers`, `overlaps` in `devkit_docs.utils.paths`, and `exists`,
`entrypoint_bearing` in `devkit_docs.features.governance.services.entrypoint_paths` (which
maps every `docs/packages/<name>/` through `devkit_docs.features.documents.services.namespaces.living_path`, registered or not, so it needs no
configuration). `devkit_spec.features.entrypoints`: `load_bundle`, `parse_boundaries` (inputs); `derive`, `aggregate`, `select`, `exclude`,
`classify_boundary`, `fold_by_directory_selectors`, `adopt_nested_selectors`,
`unmatched_selectors` (pairs); `feedback_file` (whether a path
names a spec bundle's feedback file, `specs/**/feedback/<name>.md`: derivation skips it as `excluded-tree`, and only
scope collection takes one of another bundle, `CAP-COLL-work-scope-registry`); `apply`, `collapse`, `set_entrypoints` (writing). Libraries never
print; the command renders the results.
