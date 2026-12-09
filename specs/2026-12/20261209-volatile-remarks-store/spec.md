---
id: SPEC-volatile-remarks-store
title: Decoupled Volatile Remarks with Drift Signals
summary: Stores volatile remarks as id-less per-item files outside the document index with digest-based drift and other non-blocking signals, adds devkit docs remarks add/list/renew (scrub and apply deferred until a scrub over many remarks is reported), and adds the opt-in remark layer of devkit docs area.
status: in-progress
created: 2026-12-09
depends_on:
  - SPEC-area-status-rollup-and-adr-traces
decomposed_from: PROP-area-status-and-volatile-remarks
related_capabilities:
  - CAP-DOCS-document-lookup
  - CAP-DOCS-document-model
  - CAP-DOCS-namespaces
  - CAP-GOV-evaluation-lifecycle
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-volatile-remarks-store] Decoupled Volatile Remarks with Drift Signals

## 1. Problem Statement & Motivation

Handed off from proposal PROP-volatile-remarks-store on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-volatile-remarks-store`
- Target Docs Blueprint: `PROP-volatile-remarks-store-target` (Living Spec targets for this plan and reconcile.md)

This spec carries Stage 3 (decoupled atomic volatile remarks) of the three-stage design proposal of 2026-12-09;
Stages 1 and 2 landed as `SPEC-area-status-rollup-and-adr-traces`, whose `devkit docs area` command hosts the remark
layer. The Living Spec changes are drafted in `target-docs.md`, the lasting decision is `ADR-volatile-remark-store`,
and the evidence is `MAT-volatile-remarks-store-evidence` and `MAT-volatile-remarks-store-moonshot`.

Teams and agents discover transient, situational facts that fit no durable SDD document: unverified hosts or
environments, temporary caveats, diagnostic hints and short-lived boundary warnings.

- Feedback holds actionable items and dismisses untriggered ones (`ADR-dismiss-untriggered-feedback`); a `[partial]`
  rule states a lasting limit (`ADR-rule-markers`); `.devkit/adaptive-dev.md` serves only the adaptive-dev approach
  (`CAP-DLV-adaptive-development`). Such facts already land in feedback, materials and `reconcile.md` text
  (`MAT-volatile-remarks-store-evidence` section 2).
- Notes inside capability files pollute contract diffs; one committed status file per area conflicts across the
  parallel `dev-*` worktrees that `CAP-DLV-project-policy` runs in `orchestrated` mode.

Area status and transient operational memory are separate concerns. `devkit docs area` derives area status; this spec
adds the transient memory as one small id-less file per remark outside the document index, anchored to files by
content digest, listed and renewed by command, and edited or resolved by authored changes of its file.

## 2. User Stories

- **US-1**: As a developer or agent, I want to record a non-actionable situational fact as one remark file anchored
  to the files it concerns, so that parallel branches add remarks without conflicts and without touching Living Spec
  documents.
- **US-2**: As a developer or agent, I want to list an area's remarks with drift and staleness signals and renew the
  ones I re-verified, so that stale remarks surface without Git reads and without blocking any command.
- **US-3**: As an agent reading an area's status, I want `devkit docs area --with-remarks` and the hygiene run to
  report remarks and their signals, so that one call shows the area's live caveats.

## 3. Non-Goals

1. **Scope Excluded**: scrub and apply. No review sheet, no `scrub` or `apply` command, no JSON operations and no
   batch resolution until a scrub over many remarks is reported (Planning decisions 5 and 6 of the handed-off
   proposal); a remark is edited, moved or resolved by an authored change of its file.
2. **Scope Excluded**: automatic resolution. Signals never modify, move or delete a remark.
3. **Scope Excluded**: Living Spec writes and Git. `devkit docs remarks` writes remark files only and reads no Git.
4. **Scope Excluded**: viewer rendering. `packages/devkit-viewer/` is unchanged; its endpoint requests no remark layer
   (`ADR-viewer-reduction`).
5. **Scope Excluded**: a devkit-docs dependency on devkit-spec. Every signal reads generic index state.
6. **Scope Excluded**: `rules fix` of remarks. Remark files are not quick references; no rule rewrites them or
   checks their IDs.
7. **Scope Excluded**: a promote directive and a configurable promotion threshold (provisional `3`).

## 4. Acceptance Criteria & Behavioral Contracts

Fixture workspaces below hold an indexed capability CAP-X-alpha with `area: alpha` and an anchor file `src/a.py`.
A remark ID is `<YYYYMMDDTHHMMSSZ>-<8 lower-case hex>-<slug>`.

### [AC-01] Add writes one remark file
- **Given** a workspace whose indexed documents carry the area `alpha`
- **When** `devkit docs remarks add alpha --kind unverified --target CAP-X-alpha --slug win-runner --body "Not run on Windows." --anchor src/a.py` runs
- **Then** it exits `0`, writes exactly one file `docs/remarks/alpha/<remark-id>.md` whose stem ends in `-win-runner`,
  whose frontmatter holds `kind`, `targets`, `anchors` (`path` and `digest` `sha256:<64 hex>`), `renewals: 0` and
  `created_at` and no `id`, whose body is the given text, and prints one
  `[REMARK_ADDED: <remark-id> area=alpha path=docs/remarks/alpha/<remark-id>.md]` line; with `--format json` it prints
  the keys `id`, `area`, `path`
- **And** it creates `.devkit/transient/docs/remarks.lock` and writes no other file under `docs/`

### [AC-02] Add chooses the docs root
- **Given** a registered namespace `pkg` and an area `beta` carried only by documents under `docs/packages/pkg/`
- **When** `remarks add beta ...` runs without `--namespace`
- **Then** the file is written under `docs/packages/pkg/remarks/beta/`
- **And** with `--namespace global` it is written under `docs/remarks/beta/`, and for an area carried by documents of
  two namespaces without `--namespace` under `docs/remarks/<area>/`

### [AC-03] Add validates every input and writes nothing on refusal
- **Given** the fixture workspace
- **When** `remarks add` runs with an area no indexed document carries
- **Then** it exits `2` with `DOCS_AREA_UNKNOWN` and writes no file
- **When** it runs with an unresolved `--target` or `--tracked-by` ID, an unknown `--kind`, a `--slug` outside
  `[a-z0-9]+(-[a-z0-9]+)*`, a `--valid-while` holding a line break, a slug already held by a remark of the area in any
  docs root, or an `--anchor` that is missing, not a regular file, outside the workspace after resolving links, under
  `.git/` or `.devkit/transient/`, or named `.env` or `.env.*`
- **Then** it exits `2` with one `REMARK_INPUT_INVALID` error naming every failing input and writes no file
- **And** a backticked unresolved ID in `--body` is accepted (exit `0`)
- **And** an anchor under another dot-directory such as `.github/` is accepted

### [AC-04] Anchor digests normalize line endings
- **Given** two files with the same UTF-8 text, one with LF and one with CRLF line endings, and a non-UTF-8 binary file
- **When** each is recorded as an anchor
- **Then** both text files get the same `sha256:` digest, equal to the SHA-256 of the LF text, and the binary file the
  SHA-256 of its bytes

### [AC-05] List reports remarks with their signals
- **Given** remarks of the areas `alpha` and `gamma`, where no indexed document carries `gamma`
- **When** `devkit docs remarks list` runs
- **Then** it exits `0` and prints one
  `[REMARK: <remark-id> area= kind= targets= signals= renewals= path=]` line per remark, ordered by area, then ID,
  `targets` comma-joined and `signals` comma-joined or `-`
- **And** `list gamma` is valid (exit `0`) and shows the `gamma` remark with `area-unknown`
- **And** `--kind KIND` and `--signal SIGNAL` keep only matching remarks; with no match it prints `[OK: remarks=0]`
- **And** `--namespace` and `--all-namespaces` select remarks as `devkit docs area` selects documents
- **And** `--format json` prints `remarks` records with `id`, `area`, `kind`, `targets`, `anchors`, `signals`,
  `renewals`, `valid_while`, `tracked_by`, `path`, and `notices`

### [AC-06] Signals are computed from the index and the anchor files
- **Given** remarks whose anchor file changed, whose anchor file was deleted, whose target document is historical or
  superseded, whose `tracked_by` document is historical, whose target, `tracked_by` or backticked body ID resolves to
  no document or rule, whose area directory no indexed document carries, and whose `renewals` is `3`
- **When** `remarks list` evaluates them
- **Then** each reports, in this order where several apply, `drifted`, `target-settled`, `issue-closed`,
  `unresolved`, `area-unknown` and `promotion-candidate` respectively, and a remark with none reports `signals=-`
- **And** a `PROP-<slug>` whose proposal was handed off to the only `SPEC-<slug>` is not `unresolved`
- **And** a CRLF-to-LF conversion of an anchor file is not `drifted`

### [AC-07] Renew refreshes digests and counts re-verification
- **Given** a remark with a drifted anchor and the handed-off PROP-old in `targets` and in its body
- **When** `devkit docs remarks renew <remark-id>` runs
- **Then** it exits `0`, rewrites the anchor digest to the current one, sets `renewals` to the old value plus `1`,
  writes SPEC-old in `targets`, keeps the body byte-identical (still naming PROP-old) and prints one
  `[REMARK_RENEWED: <remark-id> renewals=<n> path=<path>]` line per remark; `list` then reports no `drifted`
- **And** with `--dry-run` it prints the same lines with `dry_run=yes` and writes no file
- **And** it finds a remark under any docs root, also one whose area no indexed document carries
- **And** `--format json` prints `remarks` records with `id`, `renewals`, `path`, `dry_run`

### [AC-08] Renew refuses invalid input and writes nothing
- **Given** the fixture workspace
- **When** `remarks renew` names a remark ID no remark file has, an invalid remark file, or a remark whose stored
  anchor is missing or invalid or whose target resolves to nothing
- **Then** it exits `2` with one `REMARK_INPUT_INVALID` error naming every failing input and writes no remark, also
  for the valid remarks named with it

### [AC-09] Invalid remark files are skipped with a warning
- **Given** remark files that do not parse, lack a required field, declare `id` or `reconcile_id`, hold merge-conflict
  markers or have a stem off the remark ID grammar
- **When** `remarks list` runs
- **Then** it lists the valid remarks, skips each invalid file with one `REMARK_INVALID` warning naming it, and exits
  `0` (`1` under `--strict`)

### [AC-10] Remark files are never indexed
- **Given** a Markdown file declaring `id: CAP-X-ghost` under `docs/remarks/alpha/` and a malformed one under
  `docs/packages/pkg/remarks/alpha/`
- **When** the document index loads
- **Then** neither is a document and no `DOCS_DOCUMENT_INVALID` warning names either; the other exclusions of
  `CAP-DOCS-document-model` are unchanged

### [AC-11] Signals never block and never change a remark
- **Given** remarks carrying every signal
- **When** `remarks list`, `docs area --with-remarks` and the hygiene run evaluate them, also under `--strict`
- **Then** no signal changes an exit code and no remark file changes (bytes and modification time)

### [AC-12] Area rollup remark layer
- **Given** the area `alpha` with two remarks, one drifted, and one invalid remark file
- **When** `devkit docs area alpha --with-remarks` runs
- **Then** `AREA_SUMMARY` ends with `remarks=2 drifted=1` after `blockers=`, one
  `[AREA_REMARK: <remark-id> kind= signals= renewals= path=]` line per remark follows the last landed line kind in
  remark ID order, the invalid file yields one `REMARK_INVALID` warning, and JSON `summary` ends with `remarks` and
  `drifted` and a top-level `remarks` list of `id`, `kind`, `signals`, `renewals`, `path` precedes `notices`
- **And** without `--with-remarks` the summary shows `remarks=- drifted=-`, JSON `summary.remarks`,
  `summary.drifted` and `remarks` are `null`, no `AREA_REMARK` line or `REMARK_INVALID` warning appears and no remark
  file is read

### [AC-13] Hygiene extension reports remark signals
- **Given** remarks under `docs/` and a registered namespace's docs root with signals, and one invalid remark file
- **When** `devkit rules check --phase hygiene` runs on the whole workspace
- **Then** it reports one `REMARK_SIGNAL` notice per signal of every remark and one `REMARK_INVALID` warning per
  invalid remark file, through the `devkit.hygiene` entry point `docs-remarks`, and the notices change no exit code,
  also under `--strict`

### [AC-14] Feature boundaries hold
- **Given** the change
- **When** `devkit rules check` runs
- **Then** `RULE-architecture` accepts `devkit_docs.features.remarks` with feature edges to
  `devkit_dist.features.project` and `devkit_docs.features.documents` only, the edge from
  `devkit_docs.features.evidence` to `devkit_docs.features.remarks`, and no import of devkit-spec
- **And** `RULE-document-reference` maps a handed-off `PROP-<slug>` exactly as before through the public mapping both
  features call

## 5. Assumptions

1. The area directory is the lower-cased area; an area that is not a single path segment of letters, digits, `-`, `_`
   or `.` (and not `.` or `..`) is `REMARK_INPUT_INVALID` at `add`.
2. Remark docs roots are `docs/` and the docs root of each registered namespace; an unregistered
   `docs/packages/<name>/remarks/` is excluded from the index by path shape but read by no remark command.
3. Only `*.md` files other than `README.md` directly in `<docs-root>/remarks/<area>/` are remark files; any other
   `*.md` under `<docs-root>/remarks/` is reported `REMARK_INVALID`.
4. `created_at` is the UTC date of `add`. Unknown extra frontmatter fields are kept as written and preserved by
   `renew`, which rewrites the frontmatter in field order and keeps the body byte-identical.
5. `target-settled` and `issue-closed` use the index's browsing-historical state (historical bundle or terminal
   status, which covers a superseded decision); `area-unknown` compares against every indexed document, historical
   included, as `DOCS_AREA_UNKNOWN` does.
6. `REMARK_SIGNAL` notices come only from the hygiene extension; `list` and `area --with-remarks` show signals in
   their rows.
7. The new capability lists no use case (`usecases: []`): the reciprocal link would need a write to
   `docs/usecases/`, outside this unit's declared scope, and remarks are not documents that
   `UC-find-the-right-documents` finds.

## 6. Settled Decisions (handed-off proposal)

- Store: one file per remark at `<docs-root>/remarks/<area>/<remark-id>.md`, no `id`, excluded from the index by path
  (decisions 1, 2).
- Drift: SHA-256 content digests of anchor files, CRLF normalized for UTF-8 text, no Git, no time budget (decision 3).
- Write surface: `devkit docs remarks` in the new `devkit_docs.features.remarks` feature; the `evidence` to `remarks`
  edge supersedes in part the no-new-edge clause of `ADR-area-rollup` (decision 4, `ADR-volatile-remark-store`).
- IDs: target and `tracked_by` validated at write, body IDs never; the handed-off mapping moves from
  `RULE-document-reference`'s private helper into a public module of `devkit_docs.features.documents` (decision 8).
- Signals: generic index state, `REMARK_SIGNAL` a `NOTICE` (decisions 10, 16); invalid files skipped with
  `REMARK_INVALID` (decision 15).
- Waves: store, `add`, `renew`, signals and `list` first; `area --with-remarks` and the hygiene extension second
  (decision 13).
- Razor line: the **Remark admission** rule, the glossary term "Volatile remark" and one feedback-sweep routing line
  (decision 9); the glossary and sweep edits are deferred to a Host follow-up turn (see `tasks.md`).
