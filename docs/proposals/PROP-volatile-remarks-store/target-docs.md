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
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/steering/glossary.md
---

# [Blueprint] PROP-volatile-remarks-store: Target Living Spec Structure for Volatile Remarks

This document defines the target blueprint of the Living Spec changes proposal PROP-volatile-remarks-store makes if
it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

Rules marked "(pending q1)" or "(pending q2)" are drafted with the recommended option of that open question and
change with the user's answer.

---

## 1. System Capabilities Plan (docs/capabilities/)

### New CAP-DOCS-volatile-remarks (area `documents`, status `active` on landing)

Summary: defines the volatile remark store and `devkit docs remarks add|list|scrub|apply`: one id-less Markdown file
per transient situational fact under a docs root's `remarks/<area>/`, outside the document index, with non-blocking
drift, settled-target, closed-issue, unresolved-reference and promotion signals. `entrypoints`: the remarks feature
CLI module and its hygiene extension (`packages/devkit-docs/src/devkit_docs/features/remarks/`, created by
Development). `usecases`: `UC-find-the-right-documents`.

Scope (section 2): in scope the store, the four commands, the signals and the `docs-remarks` hygiene extension; out of
scope Living Spec document writes, Git reads, viewer rendering and automatic resolution.

Section 3 rule drafts:

1. **Remark admission**: a volatile remark MUST record a non-actionable situational fact about current behaviour: a
   caveat, an unverified host or environment, a diagnostic hint or a boundary warning. A fact with a next action
   belongs in feedback (`ADR-dismiss-untriggered-feedback`), a lasting limit of a rule in a `[partial]` rule
   (`CAP-DOCS-document-model#rule-markers`), an operating procedure in an operations document, and the
   adaptive-dev approach's mutable context in `.devkit/adaptive-dev.md` (`CAP-DLV-adaptive-development`).
2. **Remark location**: each remark MUST be one Markdown file at `<docs-root>/remarks/<area>/<remark-id>.md`, where
   `<docs-root>` is `docs/` or a registered namespace's `docs/packages/<name>/` (`CAP-DOCS-namespaces`) and `<area>`
   is the lower-cased frontmatter `area` of the area's documents; the directory is the remark's only area statement.
3. **Remark identity**: a remark ID MUST be `<UTC timestamp YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>`, its file stem,
   and its frontmatter MUST NOT declare `id`, so it is never a document (`CAP-DOCS-document-model#identity`).
4. **Remark fields**: the frontmatter MUST hold `kind` (`caveat`, `unverified`, `diagnostic` or `boundary`),
   `targets` (one or more document or rule IDs), `anchors` (zero or more `{path, digest}` with a workspace-relative file
   path and `sha256:<hex>` of its bytes), `renewals` (an integer, starting at `0`) and `created_at`, and MAY hold
   `valid_while` (one line) and `tracked_by` (one document ID); the body is the remark text.
5. **Remark writes**: `devkit docs remarks add` and `apply` MUST write only remark files of the selected docs root,
   each through an atomic replace, and MUST NOT write, move or delete a document, read Git or create a Git ref.
6. **Add**: WHEN `devkit docs remarks add AREA --kind KIND --target ID... [--anchor PATH]... [--tracked-by ID]
   [--valid-while TEXT] --body TEXT [--slug SLUG]` runs, it MUST validate every input as the **Write validation**
   rule requires, record each anchor's current digest and print `[REMARK_ADDED: <remark-id> area= path=]`.
7. **Write validation**: IF an area is unknown (`CAP-DOCS-document-lookup#unknown-area`), a target or `tracked_by` ID
   resolves to no document or rule, an anchor is not an existing workspace file, or a kind or field is invalid, THEN
   `add` and `apply` MUST write nothing and exit `2` with `DOCS_AREA_UNKNOWN` or `REMARK_INPUT_INVALID` naming every
   failing input.
8. **List**: WHEN `devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL]` runs over the selected namespaces
   (`--namespace NAME`, `--all-namespaces`, else the current directory's, as `CAP-DOCS-document-lookup#area-rollup`
   selects), it MUST print one `[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` per matching
   remark in area, then ID order, or `[OK: remarks=0]` when none match.
9. **Remark signals**: evaluating a remark MUST compute, from the document index and the anchor files only:
   `drifted` when an anchor file's current digest differs from its recorded digest or the file is missing;
   `target-settled` when a target document, or the document of a target rule, is historical
   (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`) or superseded;
   `issue-closed` when the `tracked_by` document is historical; `unresolved` when a target or `tracked_by` ID no longer
   resolves; and `promotion-candidate` when `renewals` is `3` or more.
10. **Signals never block**: signals MUST NOT change any exit code, also under `--strict`, and MUST NOT modify,
    move or delete a remark.
11. **Scrub sheet** (pending q1): WHEN `devkit docs remarks scrub AREA [--signal SIGNAL] [--output PATH]` runs, it
    MUST write one Markdown review sheet holding each matching remark's ID, fields, signals, content digest of its
    file, an action line `keep`, `renew`, `resolve: <reason>` or `update`, and its body, to `PATH` or
    `.devkit/transient/docs/remarks/<area>.md`, print `[REMARK_SHEET: <area> remarks= path=]`, and change no remark.
12. **Apply**: WHEN `devkit docs remarks apply --file PATH [--dry-run]` runs on a review sheet or a JSON list of
    operations (`add`, `update`, `renew`, `resolve`), it MUST validate the whole input before writing any file and then
    apply each operation, printing one `[REMARK_ADDED: ...]`, `[REMARK_UPDATED: ...]`, `[REMARK_RENEWED: ...]`,
    `[REMARK_RESOLVED: <remark-id> reason=]` or `[REMARK_KEPT: ...]` per remark; under `--dry-run` it MUST print the
    same lines with `dry_run=yes` and write nothing.
13. **Stale sheet**: IF a sheet entry's recorded file digest differs from the remark file's current digest, or its
    remark no longer exists, THEN `apply` MUST write nothing and exit `2` with `REMARK_SHEET_STALE` naming every stale
    entry.
14. **Renew**: a `renew` operation MUST replace each anchor's recorded digest with its current digest and add `1` to
    `renewals`.
15. **Resolve** (pending q2): a `resolve` operation MUST require a non-empty reason, delete the remark file and print
    the reason in `REMARK_RESOLVED` for the commit message; a remark MUST NOT be deleted by any other path.
16. **Remark hygiene**: devkit-docs MUST register the `devkit.hygiene` extension `docs-remarks`, which reports one
    `REMARK_SIGNAL` notice per signal of every remark of every namespace (`CAP-GOV-evaluation-lifecycle`).

Section 4: the sentinels above, JSON keys for `list` (`remarks`: `id`, `area`, `kind`, `targets`, `anchors`,
`signals`, `renewals`, `valid_while`, `tracked_by`, `path`), `apply` (`operations`: `op`, `id`, `path`, `reason`,
`dry_run`) and `scrub` (`area`, `remarks`, `path`); exit codes `0`, `2` for `DOCS_AREA_UNKNOWN`,
`REMARK_INPUT_INVALID`, `REMARK_SHEET_STALE` and argument errors; the review sheet grammar (one entry per remark,
opened by an HTML comment naming the remark ID and file digest, followed by the action line and the body).

### `CAP-DOCS-document-lookup`

Summary (section 1): add the remark layer of `area`. Section 3.8 rule draft:

10. **Area remarks**: WHERE `--with-remarks` is given, the rollup MUST read the area's remarks of the selected
    namespaces (CAP-DOCS-volatile-remarks (new), the **Remark location** draft) and report each with its kind, signals
    (the **Remark signals** draft) and renewals, and count them and the drifted ones in the summary; without it, the
    rollup MUST read no remark file and report those counts as `-`.

Section 4.2: `AREA_SUMMARY` gains `remarks=` and `drifted=` after `ops=`; `[AREA_REMARK: <remark-id> kind= signals=
renewals= path=]` lines follow the `AREA_OPS` lines, in remark ID order. Section 4.3: `area` `summary` gains `remarks`
and `drifted` (`null` without `--with-remarks`), and a `remarks` key (`null` without it, else records `id`, `kind`,
`signals`, `renewals`, `path`). Section 4.1 usage gains `--with-remarks`. `CAP-DOCS-document-lookup#area-rollup`
stays unchanged: reading remark files writes nothing.

### `CAP-DOCS-document-model`

Section 3.1, a changed rule:

2. **Index exclusions**: Replaces **Exclusions**. `README.md`, templates (`*-template.md`, `*_template.md`), files
   under a directory whose name starts with `.`, files under a docs root's `remarks/` directory
   (CAP-DOCS-volatile-remarks (new)) and symbolic links (files or directories) MUST NOT be indexed.

### `CAP-DOCS-namespaces`

Non-rule change: section 2 Scope names remark stores as following their docs root (`docs/packages/<name>/remarks/`
for a registered namespace), owned by CAP-DOCS-volatile-remarks (new); no rule changes.

### `CAP-GOV-spec-rules`

Non-rule change in the quick-references paragraph (section 3, `RULE-document-reference`): the default
`quick_references` gains `docs/remarks/**/*.md` and `docs/packages/*/remarks/**/*.md`, so backticked IDs in remark
bodies are validated and alias citations fixed like other quick references; remark frontmatter stays validated by
CAP-DOCS-volatile-remarks (new).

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

- `PADR-volatile-remark-store` becomes an accepted ADR at handoff. No existing ADR is edited or superseded:
  `ADR-archive-moves-by-author` keeps the Living Spec registry read-only, which the remark store leaves true.
