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

The CAP-DOCS-volatile-remarks drafts carry the user's q1 choice, option (c): `add`, `list`, `renew` and the signals,
with remarks edited or resolved by authored changes of their files. Scrub and apply are deferred and drafted nowhere
here (the proposal's Planning decisions 5 and 6).

---

## 1. System Capabilities Plan (docs/capabilities/)

### New CAP-DOCS-volatile-remarks (area `documents`, status `active` on landing)

Summary: defines the volatile remark store and `devkit docs remarks add|list|renew`: one id-less Markdown file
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
   `<docs-root>` is `docs/` or `docs/packages/<name>/` and `<area>` is the lower-cased area name; the directory is the
   remark's only area statement.
3. **Remark docs root**: `add` MUST write under the docs root of the namespace `--namespace NAME` names, else of the
   one namespace holding every indexed document that carries the area, historical ones included, else `docs/`.
4. **Remark selection**: `list`, `area --with-remarks` and every other command taking an `AREA` MUST read the remarks
   of every selected namespace (`--namespace NAME`, `--all-namespaces`, else the current directory's, as
   `CAP-DOCS-document-lookup#area-rollup` selects); a command naming remark IDs and the hygiene extension MUST read
   the remarks of every docs root of the workspace.
5. **Remark identity**: a remark ID MUST be `<UTC timestamp YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>`, its file
   stem, unique through its timestamp and hex part; its frontmatter MUST NOT declare `id` or `reconcile_id`. Slug
   uniqueness is only the add-time refusal of the **Write validation** draft: readers MUST accept two remarks of one
   area that share a slug (as after merging parallel worktrees).
6. **Remark fields**: the frontmatter MUST hold `kind` (`caveat`, `unverified`, `diagnostic` or `boundary`),
   `targets` (one or more document or rule IDs), `anchors` (zero or more `{path, digest}`), `renewals` (an integer,
   starting at `0`) and `created_at`, and MAY hold `valid_while` (one line) and `tracked_by` (one document ID); the
   body is the remark text.
7. **Anchor digests**: an anchor path MUST name a regular file that, after resolving symbolic links, lies inside the
   workspace, outside `.git/` and `.devkit/transient/`, and is not named `.env` or `.env.*`; its digest MUST be
   `sha256:<hex>` of the file's content with each CRLF replaced by LF when the content decodes as UTF-8, else of its
   bytes.
8. **Remark writes**: only `add` and `renew` MUST write remark files, each through an atomic replace while holding the
   workspace lock `.devkit/transient/docs/remarks.lock` from validation to the last write. Remark commands MUST NOT
   delete a remark, write, move or delete a document, read Git or create a Git ref.
9. **Add**: WHEN `devkit docs remarks add AREA --kind KIND --target ID... --slug SLUG --body TEXT [--anchor PATH]...
   [--tracked-by ID] [--valid-while TEXT] [--namespace NAME]` runs, it MUST validate every input as the **Write
   validation** rule requires, record each anchor's digest and print `[REMARK_ADDED: <remark-id> area= path=]`.
10. **Renew**: WHEN `devkit docs remarks renew REMARK-ID... [--dry-run]` runs, it MUST replace each named remark's
    anchor digests with their current digests, add `1` to `renewals`, write a handed-off `PROP-<slug>` in `targets` or
    `tracked_by` as its `SPEC-<slug>` (the **Handed-off proposal IDs** draft), leave the body unchanged and print `[REMARK_RENEWED: <remark-id> renewals= path=]`
    per remark (`dry_run=yes` and no write under `--dry-run`); `renewals` counts re-verifications. `renew` MUST
    re-validate each named remark's stored anchors and targets by the **Write validation** draft: a missing or invalid
    anchor or an unresolved target is `REMARK_INPUT_INVALID` naming it, fixed by a hand edit of the remark before
    renew.
11. **Write validation**: IF the area of an `add` is carried by no indexed document
    (`CAP-DOCS-document-lookup#unknown-area`), THEN it MUST write nothing and exit `2` with `DOCS_AREA_UNKNOWN`; IF a
    target or `tracked_by` ID resolves to no document or rule, an anchor fails the **Anchor digests** rule, a kind or
    field is invalid, an `add` slug is already held by a remark of its area, or a `renew` ID names no valid remark,
    THEN the command MUST write nothing and exit `2` with `REMARK_INPUT_INVALID` naming every failing input.
    Backticked IDs in the body MUST NOT be validated at write; they surface only as the `unresolved` signal. A
    `renew` MUST NOT require the remark's area to be known.
12. **Remark reads**: IF a `*.md` file under a remark directory does not parse, lacks a required field, declares `id`
    or `reconcile_id`, or holds merge-conflict markers, THEN every reader MUST skip it with one `REMARK_INVALID`
    warning naming the file, and a write naming it MUST be refused with `REMARK_INPUT_INVALID`.
13. **List**: WHEN `devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL]` runs, it MUST print one
    `[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` per matching remark in area, then ID order,
    or `[OK: remarks=0]` when none match; an `AREA` carried only by a remark directory is valid.
14. **Remark signals**: evaluating a remark MUST compute, from the document index and the anchor files only:
    `drifted` when an anchor's current digest differs from its recorded digest or the file is missing;
    `target-settled` when a target document, or the document of a target rule, is historical
    (`CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`) or superseded;
    `issue-closed` when the `tracked_by` document is historical; `unresolved` when a target, `tracked_by` or backticked
    body ID resolves to no document or rule; `area-unknown` when no indexed document carries the remark directory's
    area, its `[FIX]` naming a move of the remark file into the new area's directory; and `promotion-candidate` when
    the remark was renewed `3` or more times (a provisional threshold).
15. **Handed-off proposal IDs**: a `PROP-<slug>` in a remark's `targets`, `tracked_by` or body whose proposal was
    handed off MUST resolve, when read, to the only `SPEC-<slug>` by the same mapping `RULE-document-reference` applies.
16. **Signals never block**: signals MUST NOT change any exit code, also under `--strict`, and MUST NOT modify, move or
    delete a remark.
17. **Authored resolution**: a remark's body, its fields other than anchor digests, `renewals` and the `SPEC-<slug>`
    form `renew` writes for a handed-off `PROP-<slug>` in `targets` or `tracked_by`, its location and its deletion (which resolves it) MUST change only by an authored change of its file committed by its author; among
    devkit commands only `devkit docs remarks` writes remark files.
18. **Remark hygiene**: devkit-docs MUST register the `devkit.hygiene` extension `docs-remarks`, which reports one
    `REMARK_SIGNAL` notice per signal of every remark and one `REMARK_INVALID` warning per invalid remark file
    (`CAP-GOV-evaluation-lifecycle`); `REMARK_SIGNAL` is a `NOTICE` and never changes the exit code, also under
    `--strict`.

Section 4: the sentinels above; JSON keys for `add` (`id`, `area`, `path`), `renew` (`remarks`: `id`,
`renewals`, `path`, `dry_run`) and `list` (`remarks`: `id`, `area`, `kind`, `targets`, `anchors`, `signals`,
`renewals`, `valid_while`, `tracked_by`, `path`); exit codes `0`, `1` for warnings under `--strict`, `2` for
`DOCS_AREA_UNKNOWN`, `REMARK_INPUT_INVALID` and argument errors; error codes `REMARK_INPUT_INVALID` (`ERROR`),
`REMARK_INVALID` (`WARNING`), `REMARK_SIGNAL` (`NOTICE`).

Deferred, not drafted: a review-sheet `scrub` and an `apply` of the edited sheet or JSON operations wait until a
scrub over many remarks is reported; a later proposal drafts them (the proposal's Planning decisions 5 and 6).

### `CAP-DOCS-document-lookup`

Summary (section 1): add the remark layer of `area`. Section 3.8 rule draft, appended after the section's last rule
at landing (unnumbered here: `PROP-area-blockers-overlay`'s **Area blockers** rule may land first and renumber the
section; rules are cited by slug):

- **Area remarks**: WHERE `--with-remarks` is given, the rollup MUST read the area's remarks of the selected
  namespaces (CAP-DOCS-volatile-remarks, the **Remark location** draft) and report each with its kind, signals (the
  **Remark signals** draft) and renewals, and count them and the drifted ones in the summary, skipping an invalid
  remark with its `REMARK_INVALID` warning; without it, the rollup MUST read no remark file and report those counts
  as `-`.

Section 4.2: `AREA_SUMMARY` appends `remarks=` and `drifted=` as its last fields at landing (after `blockers=` when
`PROP-area-blockers-overlay` landed first); `[AREA_REMARK: <remark-id> kind= signals= renewals= path=]` lines follow
the last line kind already landed (`AREA_OPS`, or `AREA_BLOCKER` when it landed first), in remark ID order. Section 4.3:
`area` `summary` gains `remarks` and `drifted` (`null` without `--with-remarks`), and a top-level `remarks` key (`null`
without it, else records `id`, `kind`, `signals`, `renewals`, `path`) placed before `notices`, assembled where the area
JSON is assembled (`AreaRollup.to_dict` once `PROP-viewer-area-status-view` lands it), so the viewer's endpoint
returns `null` for it and ignores it as an unknown key. Section 4.1 usage gains `--with-remarks`. Section 4.5 lists
`REMARK_INVALID` for `area`. `CAP-DOCS-document-lookup#area-rollup` stays unchanged: reading remark files writes
nothing.

### `CAP-DOCS-document-model`

Section 3.1, a changed rule:

2. **Index exclusions**: Replaces **Exclusions**. `README.md`, templates (`*-template.md`, `*_template.md`), files
   under a directory whose name starts with `.`, files under `docs/remarks/` and `docs/packages/*/remarks/`
   (CAP-DOCS-volatile-remarks), and symbolic links (files or directories) MUST NOT be indexed.

The rename changes the rule ID `CAP-DOCS-document-model#exclusions` to `#index-exclusions`; the two contract markers
citing it in `packages/devkit-docs/tests/integration/features/documents/test_index.py` (lines 17 and 99) move to the new
ID in the same change.

### `CAP-DOCS-namespaces`

Non-rule change: section 2 Scope names remark stores as following their docs root (`docs/packages/<name>/remarks/`),
owned by CAP-DOCS-volatile-remarks; no rule changes.

### `CAP-GOV-evaluation-lifecycle`

Non-rule change: the hygiene-extension examples name devkit-docs' `docs-remarks` extension beside `docs-adr-traces`.

## 2. Architecture (docs/architecture/)

`ARCH-05-2-components`: the `devkit_docs.features` list gains `remarks` (the volatile remark store). In
`.devkit/architecture.toml`, `devkit_docs` features gain `remarks` with `feature_dependencies`
`devkit_dist.features.project` and `devkit_docs.features.documents`, and `devkit_docs.features.evidence` gains the edge
to `devkit_docs.features.remarks` for `area --with-remarks`. The handed-off proposal mapping that
`RULE-document-reference` applies (today the private `_handed_off` in `devkit_docs.features.governance.usecases.document_reference`)
moves into a public module of `devkit_docs.features.documents`, which governance and remarks both call, so neither
gains an edge to the other.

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

- `PADR-volatile-remark-store` becomes ADR-volatile-remark-store (accepted) at handoff. It supersedes in part
  `ADR-area-rollup`. `ADR-area-rollup` stays `accepted` and gains this line directly after its title (where
  `ADR-active-work-overlay` carries its pointer line), its only edit (the statement text of the PADR verbatim):

  ```text
  Superseded in part by `ADR-volatile-remark-store`: the clause placing the rollup in `devkit_docs.features.evidence` with no new feature edge; `area --with-remarks` adds the edge from `evidence` to `remarks`.
  ```
- `ADR-archive-moves-by-author` keeps its decision: the Living Spec registry stays read-only, and the remark store is
  not part of it.
