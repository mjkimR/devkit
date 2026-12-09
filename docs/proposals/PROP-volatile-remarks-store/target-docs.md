---
id: PROP-volatile-remarks-store-target
title: Target Living Spec Structure for PROP-volatile-remarks-store
status: draft
proposal: PROP-volatile-remarks-store
created_at: 2026-12-09
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/decisions/2026-12/20261209-area-rollup.md
  - file: docs/steering/glossary.md
---

# [Blueprint] PROP-volatile-remarks-store: Target Living Spec Structure for Volatile Remarks

This document defines the target blueprint of the Living Spec changes proposal PROP-volatile-remarks-store makes if
it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

Rules marked "(pending q1)" are drafted for q1 option (a), the exported sheet, so that option stays decidable; under
the recommended option (c) they are removed and a `devkit docs remarks renew REMARK-ID...` command applies the **Renew**
draft (open question q1 in the proposal, section 3.7). Rules marked "(pending q2)" are drafted with q2's recommended
option.

---

## 1. System Capabilities Plan (docs/capabilities/)

### New CAP-DOCS-volatile-remarks (area `documents`, status `active` on landing)

Summary: defines the volatile remark store and `devkit docs remarks add|list|scrub|apply`: one id-less Markdown file
per transient situational fact under a docs root's `remarks/<area>/`, outside the document index, with non-blocking
signals. `entrypoints`: the remarks feature CLI module and its hygiene extension
(`packages/devkit-docs/src/devkit_docs/features/remarks/`, created by Development). `usecases`:
`UC-find-the-right-documents`.

Scope (section 2): in scope the store, the commands, the signals and the `docs-remarks` hygiene extension; out of
scope Living Spec document writes, Git reads, viewer rendering and automatic resolution.

Section 3 rule drafts:

1. **Remark admission**: a volatile remark MUST record a non-actionable situational fact about current behaviour: a
   caveat, an unverified host or environment, a diagnostic hint or a boundary warning. A fact with a next action
   belongs in feedback (`ADR-dismiss-untriggered-feedback`), a lasting limit of a rule in a `[partial]` rule
   (`CAP-DOCS-document-model#rule-markers`), an operating procedure in an operations document, and the
   adaptive-dev approach's mutable context in `.devkit/adaptive-dev.md` (`CAP-DLV-adaptive-development`).
2. **Remark location**: each remark MUST be one Markdown file at `<docs-root>/remarks/<area>/<remark-id>.md`, where
   `<docs-root>` is `docs/` or `docs/packages/<name>/` and `<area>` is the lower-cased frontmatter `area` of the area's
   documents; the directory is the remark's only area statement.
3. **Remark docs root**: `add` and `scrub` MUST use the docs root of the namespace `--namespace NAME` names, else of
   the current directory's namespace (`CAP-DOCS-namespaces`), else `docs/`; `list` and the rollup read the remarks of
   every selected namespace.
4. **Remark identity**: a remark ID MUST be `<UTC timestamp YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>`, its file
   stem, and its frontmatter MUST NOT declare `id` or `reconcile_id`.
5. **Remark fields**: the frontmatter MUST hold `kind` (`caveat`, `unverified`, `diagnostic` or `boundary`),
   `targets` (one or more document or rule IDs), `anchors` (zero or more `{path, digest}`), `renewals` (an integer,
   starting at `0`) and `created_at`, and MAY hold `valid_while` (one line) and `tracked_by` (one document ID); the
   body is the remark text.
6. **Anchor digests**: an anchor path MUST name a regular workspace file, after resolving symbolic links, outside any
   directory whose name starts with `.` and not named `.env` or `.env.*`; its digest MUST be `sha256:<hex>` of the
   file's content with each CRLF replaced by LF when the content decodes as UTF-8, else of its bytes.
7. **Remark writes**: only `add` and `apply` MUST write remark files, each through an atomic replace while holding
   the area directory's lock from validation to the last write; `scrub` MUST write only its sheet. Remark commands
   MUST NOT write, move or delete a document, read Git or create a Git ref.
8. **Add**: WHEN `devkit docs remarks add AREA --kind KIND --target ID... [--anchor PATH]... [--tracked-by ID]
   [--valid-while TEXT] --body TEXT [--slug SLUG] [--namespace NAME]` runs, it MUST validate every input as the **Write
   validation** rule requires, record each anchor's digest and print `[REMARK_ADDED: <remark-id> area= path=]`.
9. **Write validation**: IF an area is unknown (`CAP-DOCS-document-lookup#unknown-area`), a target or `tracked_by` ID
   resolves to no document or rule, an anchor fails the **Anchor digests** rule, or a kind or field is invalid, THEN
   `add` and `apply` MUST write nothing and exit `2` with `DOCS_AREA_UNKNOWN` or `REMARK_INPUT_INVALID` naming every
   failing input.
10. **Remark reads**: IF a file under a remark directory does not parse, lacks a required field, declares `id` or
    `reconcile_id`, or holds merge-conflict markers, THEN every reader (`list`, `scrub`, `apply`, `area --with-remarks`,
    the hygiene extension) MUST skip it with one `REMARK_INVALID` warning naming the file, and `apply` MUST refuse an
    operation on it.
11. **List**: WHEN `devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL]` runs over the selected namespaces
    (`--namespace NAME`, `--all-namespaces`, else the current directory's, as `CAP-DOCS-document-lookup#area-rollup`
    selects), it MUST print one `[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` per matching
    remark in area, then ID order, or `[OK: remarks=0]` when none match.
12. **Remark signals**: evaluating a remark MUST compute, from the document index and the anchor files only:
    `drifted` when an anchor's current digest differs from its recorded digest or the file is missing;
    `target-settled` when a target document, or the document of a target rule, is historical
    (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`) or superseded;
    `issue-closed` when the `tracked_by` document is historical; `unresolved` when a target, `tracked_by` or backticked
    body ID resolves to no document or rule; `area-unknown` when no indexed document carries the remark directory's
    area; and `promotion-candidate` when the remark was renewed `3` or more times.
13. **Handed-off proposal IDs**: a remark ID reference `PROP-<slug>` whose proposal was handed off MUST resolve to the
    only `SPEC-<slug>`, as `RULE-document-reference` maps it, and an `update` or `renew` of the remark MUST write the
    `SPEC-<slug>` form.
14. **Signals never block**: signals MUST NOT change any exit code, also under `--strict`, and MUST NOT modify, move or
    delete a remark.
15. **Scrub sheet** (pending q1): WHEN `devkit docs remarks scrub AREA [--signal SIGNAL] [--output PATH] [--namespace
    NAME]` runs, it MUST write one Markdown review sheet holding each matching remark's ID, fields, signals, the digest
    of its file, an action line `keep`, `renew`, `resolve: <reason>` or `update`, and its body, to `PATH` or
    `.devkit/transient/docs/remarks/<area>.md`, print `[REMARK_SHEET: <area> remarks= path=]`, and change no remark.
16. **Apply** (pending q1): WHEN `devkit docs remarks apply --file PATH [--dry-run]` runs on a review sheet or a JSON
    list of operations (`add`, `update`, `renew`, `resolve`; every operation but `add` carrying the remark file's
    expected digest), it MUST validate the whole input before writing any file and then apply each operation, printing
    one `[REMARK_ADDED: ...]`, `[REMARK_UPDATED: ...]`, `[REMARK_RENEWED: ...]`, `[REMARK_RESOLVED: <remark-id>
    reason=]` or `[REMARK_KEPT: ...]` per remark; under `--dry-run` it MUST print the same lines with `dry_run=yes`
    and write nothing.
17. **Stale input** (pending q1): IF an entry's expected digest differs from the remark file's current digest, or its
    remark no longer exists, THEN `apply` MUST write nothing and exit `2` with `REMARK_INPUT_STALE` naming every stale
    entry.
18. **Partial apply** (pending q1): IF a write fails after an earlier write of the same run succeeded, THEN `apply` MUST
    stop, print the sentinels of the operations already applied, and exit `1` with `REMARK_APPLY_FAILED` naming the
    failed operation; a rerun of the same input MUST then report the applied entries as stale and change nothing.
    JSON `add` operations are not retry-safe and are reported as applied before a later failure.
19. **Renew**: a `renew` operation MUST replace each anchor's recorded digest with its current digest and add `1` to
    `renewals`; `renewals` counts re-verifications and the promotion threshold `3` is provisional.
20. **Resolve** (pending q2): a `resolve` operation MUST require a non-empty reason, delete the remark file and print
    the reason in `REMARK_RESOLVED` for the commit message; other remark commands MUST NOT delete a remark.
21. **Remark hygiene**: devkit-docs MUST register the `devkit.hygiene` extension `docs-remarks`, which reports one
    `REMARK_SIGNAL` notice per signal of every remark of every namespace and one `REMARK_INVALID` warning per invalid
    remark file (`CAP-GOV-evaluation-lifecycle`); `REMARK_SIGNAL` is a `NOTICE` and never changes the exit code, also
    under `--strict`.

Section 4: the sentinels above; JSON keys for `list` (`remarks`: `id`, `area`, `kind`, `targets`, `anchors`,
`signals`, `renewals`, `valid_while`, `tracked_by`, `path`), `apply` (`operations`: `op`, `id`, `path`, `reason`,
`dry_run`) and `scrub` (`area`, `remarks`, `path`); exit codes `0`, `1` for `REMARK_APPLY_FAILED` and for warnings
under `--strict`, `2` for `DOCS_AREA_UNKNOWN`, `REMARK_INPUT_INVALID`, `REMARK_INPUT_STALE` and argument errors; error
codes `REMARK_INPUT_INVALID`, `REMARK_INPUT_STALE`, `REMARK_APPLY_FAILED` (`ERROR`), `REMARK_INVALID` (`WARNING`),
`REMARK_SIGNAL` (`NOTICE`); the review sheet grammar (one entry per remark, opened by an HTML comment naming the remark
ID and file digest, followed by the action line and the body).

### `CAP-DOCS-document-lookup`

Summary (section 1): add the remark layer of `area`. Section 3.8 rule draft:

10. **Area remarks**: WHERE `--with-remarks` is given, the rollup MUST read the area's remarks of the selected
    namespaces (CAP-DOCS-volatile-remarks, the **Remark location** draft) and report each with its kind, signals (the
    **Remark signals** draft) and renewals, and count them and the drifted ones in the summary, skipping an invalid
    remark with its `REMARK_INVALID` warning; without it, the rollup MUST read no remark file and report those counts
    as `-`.

Section 4.2: `AREA_SUMMARY` gains `remarks=` and `drifted=` after `ops=`; `[AREA_REMARK: <remark-id> kind= signals=
renewals= path=]` lines follow the `AREA_OPS` lines, in remark ID order. Section 4.3: `area` `summary` gains `remarks`
and `drifted` (`null` without `--with-remarks`), and a `remarks` key (`null` without it, else records `id`, `kind`,
`signals`, `renewals`, `path`). Section 4.1 usage gains `--with-remarks`. Section 4.5 lists `REMARK_INVALID` for `area`.
`CAP-DOCS-document-lookup#area-rollup` stays unchanged: reading remark files writes nothing.

### `CAP-DOCS-document-model`

Section 3.1, a changed rule:

2. **Index exclusions**: Replaces **Exclusions**. `README.md`, templates (`*-template.md`, `*_template.md`), files
   under a directory whose name starts with `.`, files under `docs/remarks/` and `docs/packages/*/remarks/`
   (CAP-DOCS-volatile-remarks), and symbolic links (files or directories) MUST NOT be indexed.

### `CAP-DOCS-namespaces`

Non-rule change: section 2 Scope names remark stores as following their docs root (`docs/packages/<name>/remarks/`),
owned by CAP-DOCS-volatile-remarks; no rule changes.

### `CAP-GOV-evaluation-lifecycle`

Non-rule change: the hygiene-extension examples name devkit-docs' `docs-remarks` extension beside `docs-adr-traces`.

## 2. Architecture (docs/architecture/)

`ARCH-05-2-components`: the `devkit_docs.features` list gains `remarks` (the volatile remark store). In
`.devkit/architecture.toml`, `devkit_docs` features gain `remarks` with `feature_dependencies`
`devkit_dist.features.project` and `devkit_docs.features.documents`, and `devkit_docs.features.evidence` gains the edge
to `devkit_docs.features.remarks` for `area --with-remarks`.

## 3. Steering (docs/steering/)

`docs/steering/glossary.md`: add **Volatile remark**: a non-actionable situational fact about current behaviour kept
as one id-less file under a docs root's `remarks/<area>/`; not feedback, not a `[partial]` rule, not an operations
document and not adaptive-dev current context.

## 4. Bundle guidance (non-Living-Spec)

- The spec bundle's feedback sweep (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md`)
  gains one routing line: a non-actionable unverified or situational fact is a volatile remark
  (`devkit docs remarks add`), not feedback.
- `packages/devkit-docs/README.md` names the remarks feature and commands.

## 5. Decisions

- `PADR-volatile-remark-store` becomes an accepted ADR at handoff. It supersedes in part `ADR-area-rollup`: the
  clause placing the rollup in `devkit_docs.features.evidence` with no new feature edge; `area --with-remarks` adds
  the edge `evidence` to `remarks`. `ADR-area-rollup` stays `accepted` and gains the pointer line
  `Superseded in part by <the ADR from PADR-volatile-remark-store>: the no-new-feature-edge clause; area --with-remarks
  adds the edge from evidence to remarks.`, its only edit.
- `ADR-archive-moves-by-author` keeps its decision: the Living Spec registry stays read-only, and the remark store is
  not part of it.
