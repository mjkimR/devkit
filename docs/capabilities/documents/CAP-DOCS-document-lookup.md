---
id: CAP-DOCS-document-lookup
title: Document Lookup
summary: "Defines devkit docs resolve, refs, list and area: map IDs to paths, follow references and decision supersession both ways, browse documents by kind, status, area, field, history, namespace, owned code or active work, roll up one area with opt-in remarks, and the active-work and blockers overlays."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/active_work.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/blockers.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/cli/area.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py
created_at: 2026-10-13
---

# [CAP-DOCS-document-lookup] Document Lookup

## 1. Summary

Four commands give an agent deterministic access to the document index (`CAP-DOCS-document-model`): `devkit docs
resolve` maps document IDs and capability rule IDs to paths, `devkit docs refs` follows the references of one
document or rule in either direction and, with `--supersedes`, lists a decision's supersession pairs with their
replaced scope, `devkit docs list` browses documents with filters, and `devkit docs area` rolls up one capability area (3.8, `ADR-area-rollup`). They are the exact-match counterpart of `devkit docs search`
(`CAP-DOCS-document-search`), which ranks by meaning when the ID is not known. The active-work overlay (3.7) attaches the proposals and specs
under way to the documents they target, computed on demand by registered providers for `devkit docs show`,
`list --active-work` and `area --active-work` only, and the blockers overlay (3.9) attaches what holds a document up
(pending questions, unresolved problems and unfinished dependencies of the work targeting it, and blocking feedback on
it), computed by registered providers for `area --blockers` only. `area --with-remarks` adds the area's volatile
remarks with their signals (`CAP-DOCS-volatile-remarks`). Each call loads the index through
the parse memo of `CAP-DOCS-document-model` where the workspace has one (section 3.4 there), which never changes an
argument, output, code or exit status.

## 2. Scope & Boundary

- **In-Scope**: `resolve`, `refs` (`--supersedes` included) and `list`: arguments, options, filters, ordering, paging, text sentinels, JSON
  keys, exit codes and error codes; the active-work overlay's extension point `devkit.docs.active_work`, its document
  matching and `list --active-work`; the blockers overlay's extension point `devkit.docs.blockers`, its document
  matching and `area --blockers`; the `devkit docs area` rollup and its `--with-remarks` layer.
- **Out-of-Scope** (Non-Goals):
  - Ranking by meaning: `CAP-DOCS-document-search`.
  - Per-rule test evidence (`devkit docs evidence`): `CAP-DOCS-contract-evidence`.
  - Computed rule status and the rule lookup (`devkit docs show`): `CAP-DOCS-contract-evidence`.
  - Namespace semantics (membership, default selection): `CAP-DOCS-namespaces`; this capability only applies them.
  - Per-kind listing extras: filters by linked use case or capability (`--with-usecase`, `--with-cap`) and a `--sort`
    option. Scope Excluded: `list` filters by the generic fields and `--where` below; proposal priority and size,
    feedback severity, scope and kind are `--where` fields. When to Reconsider: when agents repeatedly combine
    `refs` and `list` by hand for one of these questions.
  - Comparison operators, substring or pattern matching in `--where`: it matches whole values.
  - Validating references: `RULE-document-reference` (`CAP-GOV-spec-rules`).
  - Computing which work is active and which documents it targets: the provider's owner (devkit-spec:
    `CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`).
  - Computing what blocks a unit (envelope hold state, unfinished dependencies, blocking feedback): the provider's
    owner (devkit-spec: `CAP-DLV-proposal-planning`).

## 3. Business Rules & Policies

### 3.1 Common

1. **Workspace**: every command takes `-w/--workspace-root` (default: the devkit project containing the current
   directory), `--format text|json` and devkit's output options (`-q`, `-v`, `--strict`), as every `devkit docs`
   command does (`CAP-HARN-command-mount`). Paths in the output MUST be workspace-relative.
2. **Warnings and notices**: files the index left out are `DOCS_DOCUMENT_INVALID` warnings, and an unknown
   `list --status` value is a `DOCS_LIST_STATUS_UNKNOWN` notice and an unmatched `list --area` text a
   `DOCS_LIST_AREA_NO_MATCH` notice (3.4); all go to stderr (under `notices` in JSON).
   They MUST NOT change the exit code, except a warning under `--strict`.
3. **Namespaces ignored for identity**: `resolve` and `refs` (`--supersedes` included) MUST resolve IDs repository-wide whatever namespace is
   selected; only `list` (and `search`) narrows by namespace.

### 3.2 `devkit docs resolve ID...`

1. **Resolved documents**: Prints one `[DOCUMENT: ...]` line per resolved ID, in argument order. An ID argument may
   be an alias (`CAP-DOCS-document-model` section 3.5): the line names the canonical document and adds
   `alias=<alias>`; no notice is emitted.
2. **Resolve errors**: each unresolved or duplicated ID (a colliding alias included) or rule ID MUST be reported as an
   error after the lines that did resolve (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`,
   `DOCS_RULE_DUPLICATE`); the command then exits `2`.
3. **Resolved rules**: WHEN an argument is a rule ID `<CAP ID>#<slug>` (`CAP-DOCS-document-model` section 3.6),
   `resolve` MUST print one
   `[CAP_RULE: <CAP ID>#<slug> document=<CAP ID> document_status= path= line= name=]` line in argument order among
   the `[DOCUMENT: ...]` lines, with the canonical rule ID, the capability's own `status` as `document_status`, the
   rule's line and its bold name; a document part written as an alias adds `alias=<alias>`. A rule has no `status`
   of its own here (`ADR-rule-references`).

### 3.3 `devkit docs refs ID`

1. `--direction out` (default) lists the documents ID references; `--direction in` the documents that reference ID.
2. One `[REF: <id> ...]` line per document on the other side, in ID order. `fields` lists where the references are
   (`body` or frontmatter field names, sorted, comma-separated), `count` how many references there are. A document
   argument counts every rule citation of the document as a reference to it.
3. `path=-` and `status=-` mark an ID that no single document declares: a dangling reference, or a duplicated ID.
4. The `proposal` provenance field is not a reference and MUST NOT appear.
5. **Refs errors**: an unresolvable ID argument fails with `DOCS_ID_UNRESOLVED` or `DOCS_ID_DUPLICATE`, and an
   unresolvable rule ID with `DOCS_RULE_UNRESOLVED` or `DOCS_RULE_DUPLICATE` (exit `2`); an alias argument names its
   document.
6. **Aliases**: `--direction in` includes references written with an alias that resolves to the document;
   `--direction out` groups a reference written with an alias under its canonical ID, as one target with the
   references written either way.
7. **Rule refs**: WHEN the argument is a rule ID `<CAP ID>#<slug>`, `--direction in` MUST list the documents whose
   citations name that rule (the document part its ID or a resolving alias, the fragment exactly the slug) and
   `--direction out` the references written inside the rule's extent, with the same lines, paging and JSON page
   shape; the JSON `id` and `[NEXT_CMD: ...]` carry the canonical rule ID.

### 3.3a `devkit docs refs ID --supersedes`

A decision's frontmatter `supersedes` is decision metadata, not a reference edge (`CAP-DOCS-document-model`), so
`refs` without the flag reports a superseded decision only where the body cites it. `--supersedes` lists the
supersession pairs instead; without it `refs` output is unchanged.

1. **Decision identity**: `refs --supersedes` MUST accept an ADR or PADR ID or alias; a rule ID `<CAP ID>#<slug>` or
   another kind fails with `ARGUMENT_INVALID` (exit `2`, fix "Pass an ADR or PADR ID or alias"). Unresolved and
   duplicated IDs retain the common lookup failures.
2. **Both directions**: `--direction out` MUST emit one
   `[REF: <id> path= status= scope= line= text=]` per `supersedes` entry of ID, and `--direction in` one per ADR
   naming ID in `supersedes`, in canonical ID order, paged like `refs` with `[PAGE: ...]` and a `[NEXT_CMD: ...]`
   that repeats `--supersedes`.
3. **Scope**: a pair MUST carry `scope=whole` when its earlier ADR is `superseded` and `superseded_by` names the
   later decision, else `scope=partial`.
4. **Source text**: `line` and `text` MUST identify the later decision's statement for this pair; absence is `-`
   in text and `null` in JSON. The text retains source markup. `path=-` and `status=-` mark an entry no single
   document declares. The index and `refs` graph remain unchanged.

### 3.4 `devkit docs list [KIND]...`

1. **Kinds**: `KIND...` restricts to `capability`, `usecase`, `ux`, `architecture`, `decision`, `proposal`,
   `proposal-decision`, `spec`, `plan`, `tasks`, `reconcile`, `feedback`, `material`, `milestone`, `design`, `domain`, `operations` (default: all).
2. **Filters** (all combine with AND; `list` has no text filter: look up an ID or title text with `devkit docs search`,
   `CAP-DOCS-document-search`):
   - `--status/-s a,b`: comma-separated statuses, compared case-insensitively. A given `--status` replaces the default
     history hiding: the documents whose status it names are listed whatever their history. Status vocabularies
     come from the templates, which a project may override, so a value is never rejected: one that no indexed
     document of the selected kinds (every kind without `KIND`) carries as the status `list` shows (a status
     overlay's value where one applies, 3.6), historical or in another namespace included, adds one `DOCS_LIST_STATUS_UNKNOWN` notice naming those values, with the statuses that do occur in
     its `[FIX]` (`SPEC-list-unknown-status`). The filter still applies as given, so a valid status no document carries yet
     gives an empty page plus the notice.
   - `--area/-a TEXT`: case-insensitive substring of the frontmatter `area`; a text no selected document's area
     contains adds a notice (`CAP-DOCS-document-lookup#area-without-a-match`).
   - `--where FIELD=VALUE[,VALUE...]` (repeatable): documents whose frontmatter `FIELD` holds one of the values. The
     field name is case-sensitive; values are compared case-insensitively after trimming against the parsed value:
     a scalar's text, `true`/`false` for a boolean, the ISO 8601 form of a date or timestamp, any scalar element of a
     list. A missing field, `null` or a mapping never matches. Each `--where` must match. An item without `=`, field
     or value MUST fail with `ARGUMENT_INVALID` (exit `2`, nothing on stdout).
   - `--history`: include historical documents: files of completed spec bundles, their feedback aside, done or
     dropped milestones, and documents of a terminal status (feedback `resolved`, `promoted`, `dismissed`,
     `forwarded`; decision `superseded`; proposal `rejected`; `retired` Living Spec documents;
     `CAP-DOCS-document-model#historical-documents` and `CAP-DOCS-document-model#terminal-statuses`). Hidden by default
     whatever kinds are selected, so `list feedback` and `list feedback spec` select alike
     (`ADR-terminal-statuses-are-historical`). Historical IDs remain resolvable and their incoming membership remains
     queryable.
   - `--file PATH`: documents whose frontmatter `entrypoints` overlap the workspace-relative path: an entry equal to
     it, under it, or a directory containing it (whole path segments, case-sensitive; `CAP-TRACE-code-entrypoints`).
     The path need not exist, so a deleted file still finds its documents; a path that breaks the entrypoint path
     contract (absolute, a glob, a `..` segment) MUST fail with `DOCS_ENTRYPOINTS_PATH_INVALID` (exit `2`) before
     any document is read. Only capabilities, use cases and canonical DESIGN documents declare `entrypoints`; DOMAIN/OPS do not.
   - `--namespace NAME` / `--all-namespaces`: the namespace selection (`CAP-DOCS-namespaces`). Default: the namespace
     of the current directory plus the global documents.
   - `--active-work`: documents an active-work provider attaches at least one item to
     (`CAP-DOCS-document-lookup#list-opt-in`).
3. **Order**: kind order (the table of `CAP-DOCS-document-model`), then, for feedback, `severity` (`critical`,
   `blocked`, `workaround`, `noise`, then any other or missing value, case-insensitive), then ID, then path.
4. **Line fields**: `kind`, `status`, `path`, the fields a status overlay adds (3.6), `tasks` (`<checked>/<total>` of the `tasks.md` beside a spec, counted
   as devkit counts checklist items; `-` for other kinds or without `tasks.md`), on proposal lines only `task_kind`,
   `planning_effort` and `dev_effort` (`-` when absent), on feedback lines only `severity`,
   `scope` and `target` (`-` when absent), `namespace` (only in a workspace that registers namespaces), `title`.
   With `--active-work` only, `active_work` (the comma-separated work IDs of the document's items, 3.7) follows the
   overlay fields.

5. **Area without a match**: When `--area` is given with a non-empty text and no document that every other filter
   selects (`KIND`, `--status`, `--where`, `--file` and the namespace selection, historical documents included)
   has an area containing it, `list` MUST add one `DOCS_LIST_AREA_NO_MATCH` notice naming the text, with the
   distinct non-empty areas of those documents, sorted, in its `[FIX]` (`SPEC-docs-list-area-notice`). The filter
   still applies as given, so the page is empty, and the exit code is unchanged, also under `--strict`. An area
   that only hidden historical documents carry is a match: the page's `hidden` counts them and no notice is added.

### 3.5 Paging (`refs`, `list`)

1. `--limit/-n` (default `20`, `0` for all) and `--offset` (default `0`). A negative value MUST fail with devkit's
   `ARGUMENT_INVALID`.
2. The output ends with `[PAGE: total= offset= limit= count= next=]`; `next` is the offset of the next page, `-` on
   the last one. `list` adds `hidden=<n>` last: the documents that match every other filter but were left out as
   historical (`0` with `--history` or `--status`).
3. When more items follow, `[NEXT_CMD: uv run devkit docs ...]` repeats the command with every given filter, `-w` when it
   was given, `--limit` and the next `--offset`; each `--where` is repeated as given, in order, and `--active-work`
   when it was given.
4. When `hidden` is above zero, `list` prints `[HISTORY_CMD: uv run devkit docs list ... --history]` last: the command with
   every given filter (`--active-work` included), `--history`, `-w` when it was given and `--limit` when it is not the
   default.

### 3.6 Status Overlays (`list`)

1. **Registration**: `list` MUST load every callable registered in the entry-point group `devkit.docs.status_overlay`,
   in entry-point name order (then value). Each is called as `overlay(root, documents)` and returns
   `{document ID: {field: text}}`.
2. **Shown status**: WHERE an overlay sets `status` for a document, `list` MUST show that value as the document's
   status and MUST apply `--status` and the `DOCS_LIST_STATUS_UNKNOWN` notice (3.4) to it.
3. **Extra fields**: every other field an overlay sets MUST be added to the document's line, after `path`, and to its JSON
   record.
4. **Precedence**: IF two overlays set the same field of one document, THEN the one loaded later MUST win.
5. **Reserved fields**: an overlay MAY set `status` but MUST NOT set a field `list` already shows (`id`, `kind`,
   `path`, `title`, `area`, `summary`, `namespace`, `historical`, `tasks`, `active_work` (3.7), the proposal fields
   and the feedback fields), whether or not `--active-work` is given.
6. **Failure isolation**: IF an overlay fails to load, raises, returns anything other than a mapping of document IDs to
   mappings of text fields (one that raises while it is read included), names a field other than a lower-case
   identifier (`[a-z][a-z0-9_]*`), or sets a reserved field, THEN `list` MUST leave that overlay's whole result out,
   add one `DOCS_OVERLAY_FAILED` warning naming it (`extension: <name>`), and still apply the other overlays; the exit
   code is that of any other warning (4.4).
7. **Display only**: an overlay MUST NOT write a document; `resolve`, `refs`, `search` and the rules read the
   declared status. Without a registered overlay, `list` shows the declared status.
8. **devkit-spec's overlay**: devkit-spec registers `spec =
   devkit_spec.features.proposals.services.planning:planning_overlay`: a `draft` proposal whose `plan-<slug>` branch
   exists, locally or fetched, is shown with `status=reviewing` and `planning_branch`
   (`CAP-DLV-proposal-planning#discovery-is-dynamic`, `ADR-document-system`).

### 3.7 Active-Work Overlay (`show`, `list --active-work`, `area --active-work`)

1. **Active-work providers**: WHEN `devkit docs show`, or `list` or `area` given the option `--active-work`, computes
   active work,
   devkit-docs MUST call every callable registered in the entry-point group `devkit.docs.active_work`, in entry-point
   name order (then value), as `provider(root, documents)`, and read its result as work items, each with a work `id`, a
   `kind` (`proposal` or `spec`), a `status`, a `ref` (the branch it was read from, none for the current checkout) and
   the workspace-relative document `paths` it targets, each with a `via` (`targets`, `reconcile` or `owns`), plus the
   sources it skipped, each with a reason.
2. **Document-level matching**: devkit-docs MUST attach a work item to a document only when one of the item's `paths`
   equals the document's indexed workspace-relative path, so a directory path, a path no indexed document has and a rule
   fragment match nothing; one document MAY carry several items, ordered by work ID then `ref`, and a work ID that
   several providers report for one document is kept once, from the provider loaded first.
3. **No overlay without a provider**: WHILE no provider is registered, the active-work overlay MUST be empty and add no
   notice: devkit-docs reads no work status, branch or work-document layout itself.
4. **Provider failure isolation**: IF a provider fails to load, raises or returns a malformed result, THEN devkit-docs
   MUST leave that provider's whole result out, add one `DOCS_OVERLAY_FAILED` warning naming it (`extension: <name>`)
   and still apply the other providers.
5. **Skipped sources reported**: WHEN a provider reports skipped sources, devkit-docs MUST add one
   `DOCS_ACTIVE_WORK_PARTIAL` notice listing each source with its reason, and the exit code MUST NOT change, also under
   `--strict`.
6. **Active work is read-only**: computing active work MUST NOT write a file, fetch, or create, move or delete a Git
   ref, and `resolve`, `refs`, `search` and the rules MUST NOT compute it.
7. **List opt-in**: WHEN `list` is given `--active-work`, it MUST keep only the documents every other filter selects
   that carry at least one active-work item, before paging, and add their work IDs to each line and the items to each
   JSON record; without the option `list` MUST NOT call any active-work provider.

### 3.8 Area Rollup (`devkit docs area AREA`)

1. **Area rollup**: WHEN `devkit docs area AREA` runs, devkit-docs MUST compute the area's rollup from the document
   index of the selected namespaces (`--namespace NAME`, `--all-namespaces`, else the current directory's, as `list`
   selects; `CAP-DOCS-namespaces`) on that call and MUST NOT write a file, fetch, or create, move or delete a Git ref.
2. **Area membership**: the rollup MUST select as the area's documents every current indexed document whose frontmatter
   `area` equals `AREA` case-insensitively, and MUST NOT match a substring.
3. **Unknown area**: IF no indexed document of the selected namespaces, historical ones included, has the frontmatter
   `area` `AREA`, THEN `area` MUST exit `2` with `DOCS_AREA_UNKNOWN`, its `[FIX]` listing the areas those documents
   carry.
4. **Capability rows**: the rollup MUST report each area capability with its status, its rule count, its planned and
   partial rule counts by `CAP-DOCS-contract-evidence#computed-status` and its `entrypoints` count.
5. **Evidence opt-in**: WHERE `--with-evidence` is given, the rollup MUST add each capability's linked and unlinked rule
   counts from the evidence sources `CAP-DOCS-contract-evidence#evidence-report` runs; without it, the rollup MUST run
   no evidence source and report those counts as `-`. A collection that cannot run adds the warning
   `RULE_EVIDENCE_UNCOLLECTED` and reports those counts as `-`, and an unavailable source adds its
   `EVIDENCE_SOURCE_UNAVAILABLE` warning, as `devkit docs show` does (`CAP-DOCS-contract-evidence` section 4).
6. **Related decisions**: the rollup MUST report every accepted decision with a reference or a parsed outcome trace
   (`CAP-DOCS-document-model#outcome-traces`) whose target is an area document or one of its rules, with the count of
   its traces into the area and how many of those are planned and stale (`CAP-DOCS-document-model#trace-state`), and
   MUST leave out superseded decisions.
7. **Related operations guides**: the rollup MUST report every operations document that an area document lists in
   `related_operations` or that references an area document.
8. **Area active work**: WHERE `--active-work` is given, the rollup MUST attach active work to every area capability
   and other area document as `CAP-DOCS-document-lookup#active-work-providers` and
   `CAP-DOCS-document-lookup#document-level-matching` define and report each document's work IDs; without it, the
   rollup MUST NOT call an active-work provider and MUST show `active_work=-`.
9. **Area blockers**: WHERE `--blockers` is given, the rollup MUST report each blocker attached to an area document by
   `CAP-DOCS-document-lookup#blocker-matching`, once per blocker and document, and the count of distinct blockers
   attached to at least one area document; without it, the rollup MUST NOT call a blocker provider and MUST show
   `blockers=-`.
10. **Area notices never fail**: notices the rollup adds MUST NOT change the exit code, also under `--strict`; a
   warning keeps the exit code of any other warning (section 4.4).
11. **Area remarks**: WHERE `--with-remarks` is given, the rollup MUST read the area's remarks of the selected
   namespaces (`CAP-DOCS-volatile-remarks#remark-location`, `CAP-DOCS-volatile-remarks#remark-selection`), report each
   with its kind, signals (`CAP-DOCS-volatile-remarks#remark-signals`) and renewals, and count them and the drifted
   ones in the summary, skipping an invalid remark with its `REMARK_INVALID` warning; without it, the rollup MUST read
   no remark file and report those counts as `-`.

Capabilities are reported by ID, the other area documents in kind order (the table of `CAP-DOCS-document-model`), then
ID, and decisions and operations documents by ID. The summary names the area as its first document writes it.
`area` takes no paging option and prints text and JSON only (`ADR-area-rollup`).

### 3.9 Blockers Overlay (`area --blockers`)

1. **Blocker providers**: WHEN `devkit docs area` given `--blockers` computes blockers, devkit-docs MUST call every
   callable registered in the entry-point group `devkit.docs.blockers`, in entry-point name order (then value), as
   `provider(root, documents)`, and read its result as blocker items, each with an `id`, a `kind` (`problem`,
   `question`, `dependency` or `feedback`), a one-line `summary`, a `source` reference and the workspace-relative
   document `paths` it targets, plus the sources it skipped, each with a reason.
2. **Blocker matching**: devkit-docs MUST attach a blocker to a document only when one of its `paths` equals the
   document's indexed workspace-relative path; one document MAY carry several blockers, ordered by blocker ID, and a
   blocker ID that several providers report is kept once, from the provider loaded first.
3. **No blockers without a provider**: WHILE no provider is registered, the blockers overlay MUST be empty and add no
   notice: devkit-docs reads no work status, envelope, feedback severity or branch for blockers itself.
4. **Blocker provider failure isolation**: IF a blocker provider fails to load, raises or returns a malformed result,
   THEN devkit-docs MUST leave that provider's whole result out, add one `DOCS_OVERLAY_FAILED` warning naming it
   (`extension: <name>`) and still apply the other providers.
5. **Skipped blocker sources reported**: WHEN a blocker provider reports skipped sources, devkit-docs MUST add one
   `DOCS_BLOCKERS_PARTIAL` notice listing each source with its reason, and the exit code MUST NOT change, also under
   `--strict`.
6. **Blockers are read-only**: computing blockers MUST NOT write a file, fetch, or create, move or delete a Git ref,
   and `show`, `list`, `resolve`, `refs`, `search` and the rules MUST NOT compute them.

devkit-docs collapses whitespace in a blocker's `summary` to single spaces. The provider contract is plain data:
`{"items": [{"id", "kind", "summary", "source", "paths": [<path>, ...]}], "skipped": [{"source", "reason"}]}`; `id`,
`summary` and `source` are nonempty text.

## 4. Interfaces & Data Contracts

### 4.1 Usage

```bash
devkit docs refs ADR-example --supersedes            # the decisions it supersedes, with replaced scope
devkit docs refs ADR-example --supersedes --direction in  # the ADRs superseding it
devkit docs resolve CAP-CORE-search UC-find-docs     # the path of each ID
devkit docs resolve 'CAP-CORE-search#ranking'       # the path and line of one capability rule
devkit docs refs 'CAP-CORE-search#ranking' --direction in  # who cites that rule
devkit docs refs CAP-CORE-search                      # what it references
devkit docs refs CAP-CORE-search --direction in       # what references it
devkit docs list usecase --status active --area core  # browse
devkit docs list capability --file src/engine/        # documents owning a code path
devkit docs list spec --history --all-namespaces      # completed bundles too, every package
devkit docs list milestone --history                 # include done/dropped milestones
devkit docs list feedback --where severity=critical -n 0   # open critical feedback (settled ones are historical)
devkit docs list feedback --status resolved            # resolved feedback, without --history
devkit docs list capability --active-work             # capabilities an active proposal or spec targets
devkit docs area documents                            # one area's capabilities, documents, decisions and guides
devkit docs area documents --with-evidence --active-work   # with linked/unlinked counts and active work
devkit docs area documents --blockers                 # with the blockers holding the area's documents
devkit docs area documents --with-remarks             # with the area's volatile remarks and their signals
```

### 4.2 Text Output

```text
[DOCUMENT: UC-find-docs kind=usecase status=active path=docs/usecases/core/UC-find-docs.md]
[REF: UC-find-docs path=docs/usecases/core/UC-find-docs.md status=active fields=body,usecases count=2]
[REF: UC-removed path=- status=- fields=body count=1]
[DOCUMENT: SPEC-search kind=spec status=draft path=specs/2026-10/20261002-search/spec.md tasks=1/2 title="Search"]
[DOCUMENT: PROP-search kind=proposal status=draft path=docs/proposals/PROP-search/proposal.md task_kind=feature planning_effort=medium dev_effort=medium title="Search"]
[DOCUMENT: FB-slow-sync kind=feedback status=open path=specs/2026-10/feedback/20261013-slow-sync.md severity=critical scope=upstream target="devkit sync" title="Sync blocks"]
[PAGE: total=42 offset=0 limit=20 count=20 next=20 hidden=3]
[NEXT_CMD: uv run devkit docs list spec --limit 20 --offset 20]
[HISTORY_CMD: uv run devkit docs list spec --history]
```

`resolve` prints `[DOCUMENT: <id> kind= status= path=]`, with `alias=<alias>` appended when the argument was an
alias, and for a rule ID
`[CAP_RULE: <CAP ID>#<slug> document=<CAP ID> document_status= path= line= name=]`, with `alias=<alias>` appended
when the document part was an alias; `list` prints
`[DOCUMENT: <id> kind= status= path= [overlay fields] tasks= task_kind= planning_effort= dev_effort= severity= scope= target= namespace= title=]`, `tasks=` only on spec lines, `task_kind=`, `planning_effort=` and `dev_effort=` only on proposal lines, `severity=`, `scope=` and
`target=` only on feedback lines, `namespace=` only with registered namespaces, and the overlay fields (3.6), such as
`planning_branch=`, only on documents an overlay names; with `--active-work` only, `active_work=<work IDs>` follows the
overlay fields. Values follow devkit's sentinel conventions: `-` for empty, `yes`/`no` for booleans, a JSON
string when the value holds whitespace, quotes, brackets, `=` or a backslash.

`refs --supersedes` prints `[REF: <id> path= status= scope=whole|partial line= text=]` per pair, then the page lines.

`area` prints, one per line and in this order:

```text
[AREA_SUMMARY: documents caps=7 active=7 planned=0 rules=172 planned_rules=0 partial_rules=0 docs=1 adrs=43 ops=1 blockers=1 remarks=1 drifted=1]
[AREA_CAP: CAP-DOCS-document-lookup status=active rules=42 planned=0 partial=0 linked=- unlinked=- entrypoints=4 active_work=-]
[AREA_DOC: UC-find-the-right-documents kind=usecase status=active active_work=- path=docs/usecases/documents/UC-find-the-right-documents.md]
[AREA_DECISION: ADR-area-rollup status=accepted traces=4 planned_traces=0 stale_traces=0 path=docs/decisions/2026-12/20261209-area-rollup.md]
[AREA_OPS: OPS-search-mode-and-model-routing status=active path=docs/operations/OPS-search-mode-and-model-routing.md]
[AREA_BLOCKER: SPEC-example:worker-02.yaml#q1 kind=question doc=CAP-DOCS-document-lookup source=dev-example:specs/2026-12/20261209-example/envelopes/worker-02.yaml summary="Which order?"]
[AREA_REMARK: 20261209T101500Z-3fa9c2d1-lookup-cache-caveat kind=caveat signals=drifted renewals=0 path=docs/remarks/documents/20261209T101500Z-3fa9c2d1-lookup-cache-caveat.md]
```

`AREA_SUMMARY` counts the area capabilities (`caps`, of which `active` and `planned` by status), their rules, planned
rules and partial rules, the other area documents (`docs`), the related decisions (`adrs`) and operations documents
(`ops`), the distinct blockers attached to at least one area document (`blockers`, `-` without `--blockers`), and
last the area's remarks (`remarks`) and those with the `drifted` signal (`drifted`), both `-` without
`--with-remarks`. `linked=` and `unlinked=` are `-` without `--with-evidence`, and `active_work=` lists work IDs
comma-separated, `-` without `--active-work` or without work. With `--blockers`, one
`[AREA_BLOCKER: <blocker ID> kind= doc=<document ID> source= summary=]` line per blocker and area document it
attaches to follows the `AREA_OPS` lines, ordered by document ID, then blocker ID. With `--with-remarks`, one
`[AREA_REMARK: <remark-id> kind= signals= renewals= path=]` line per remark follows them, in remark ID order,
`signals` comma-joined or `-`.

### 4.3 JSON Keys (`--format json`)

| Command | Keys |
| --- | --- |
| `resolve` | `documents` (document records: `id`, `kind`, `path`, `status`, `title`, `area`, `summary`, plus `alias`: the alias argument, `null` for a declared ID), `rules` (one per rule ID argument: `id` the canonical rule ID, `document`, `slug`, `name`, `path`, `line`, `document_status`, `alias`), `errors` (advisory objects), `notices` |
| `refs` | `id` (the canonical document or rule ID), `direction`, `total`, `offset`, `limit`, `items` (`id`, `path`, `status`, `references`: `target`, `source`, `path`, `field`, `line`, `column`, `bracket`, `rule`; a rule marker yields no reference), `notices`; `path` and `status` are `null` for an ID no single document declares; with `--supersedes`, also `supersedes: true` and `items` (`id`, `path`, `status`, `scope`, `line`, `text`) |
| `area` | `area`, `summary` (`caps`, `active`, `planned`, `rules`, `planned_rules`, `partial_rules`, `docs`, `adrs`, `ops`, `blockers`, `remarks`, `drifted`), `capabilities` (`id`, `status`, `path`, `rules`, `planned`, `partial`, `linked`, `unlinked`, `entrypoints`, `active_work`), `documents` (`id`, `kind`, `status`, `path`, `active_work`), `decisions` (`id`, `status`, `path`, `traces`, `planned_traces`, `stale_traces`), `operations` (`id`, `status`, `path`), `blockers`, `remarks`, `notices`; `linked` and `unlinked` are `null` without `--with-evidence`, `active_work` is `null` without `--active-work`, else a list of `{"id", "kind", "status", "ref", "via"}`; `summary.blockers` and `blockers` are `null` without `--blockers`, else the count and a list of `{"id", "kind", "summary", "source", "documents"}` ordered by ID, `documents` the area document IDs the blocker attaches to; `summary.remarks`, `summary.drifted` and `remarks` are `null` without `--with-remarks`, else the counts and a list of `{"id", "kind", "signals", "renewals", "path"}` in remark ID order |
| `list` | `total`, `hidden` (the page line's `hidden`), `offset`, `limit`, `namespace` (the selection, `null` for every namespace), `documents` (document records plus `namespace`, `historical` (`true` for a document historical by `CAP-DOCS-document-model#historical-documents` or `CAP-DOCS-document-model#terminal-statuses`), `tasks` (spec records); proposal records also `task_kind`, `planning_effort`, `dev_effort`; feedback records also `severity`, `scope`, `target`; a key without a value is left out; the fields of a status overlay (3.6), its `status` replacing the declared one; with `--active-work` only, `active_work`: a list of `{"id", "kind", "status", "ref", "via"}`, `ref` `null` for the current checkout), `notices` |

### 4.4 Exit Codes

`0` success; `2` an unresolved or duplicated ID or rule ID, an unknown area (`area`), or an argument error. Warnings exit `0` (`1` under `--strict`);
notices always exit `0`.

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `DOCS_ID_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedIdError` | No document declares the ID. |
| `DOCS_ID_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateIdError` | More than one document declares the ID; `[TARGET]` lists them. |
| `DOCS_RULE_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.UnresolvedRuleError` | `resolve`, `refs`: a rule ID whose fragment is not a valid slug or names no rule of the resolved capability. |
| `DOCS_RULE_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `devkit_docs.base.errors.DuplicateRuleError` | `resolve`, `refs`: several rules of the capability share the slug; `[TARGET]` lists their lines. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `DocumentInvalidWarning` | A file under `docs/` or `specs/` cannot be read or has malformed frontmatter; it is left out. A `refs` that then fails (`DOCS_ID_UNRESOLVED`) still reports these warnings, before the error in text and under `notices` of `{"error": ...}` in JSON. |
| `DOCS_AREA_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.AreaUnknownError` | `area`: no document of the selected namespaces, historical ones included, has the frontmatter `area` given (`CAP-DOCS-document-lookup#unknown-area`); `[FIX]` lists the areas those documents carry. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | A rule ID or non-decision ID with `refs --supersedes`; a negative `--limit` or `--offset`; a `--where` item without `=`, field or value; an unknown `--namespace`, or `--namespace` combined with `--all-namespaces` (`list`, `area`). |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `list`: a malformed `[tool.docs]` table, namespaces included (`CAP-DOCS-namespaces`). |
| `DOCS_ENTRYPOINTS_PATH_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.EntrypointsPathError` | `list --file`: the path breaks the entrypoint path contract (`CAP-TRACE-code-entrypoints`). |
| `DOCS_OVERLAY_FAILED` | `WARNING` | `devkit_docs.base.errors.OverlayFailedWarning` | `list`: a `devkit.docs.status_overlay` extension failed to load, raised, returned a malformed result, named a field that is no lower-case identifier or set a reserved field (3.6); `list --active-work`, `area --active-work` and `show`: a `devkit.docs.active_work` provider failed to load, raised or returned a malformed result (`CAP-DOCS-document-lookup#provider-failure-isolation`); `area --blockers`: a `devkit.docs.blockers` provider failed to load, raised or returned a malformed result (`CAP-DOCS-document-lookup#blocker-provider-failure-isolation`). Its result is left out and the detail names it (`extension: <name>`). The exit code is that of any other warning (4.4). |
| `DOCS_ACTIVE_WORK_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.ActiveWorkPartialNotice` | `list --active-work`, `area --active-work` and `show`: a provider skipped sources (`CAP-DOCS-document-lookup#skipped-sources-reported`); `[DETAIL]` lists `<source>: <reason>`. The exit code is unchanged, also under `--strict`. |
| `DOCS_BLOCKERS_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.BlockersPartialNotice` | `area --blockers`: a blocker provider skipped sources (`CAP-DOCS-document-lookup#skipped-blocker-sources-reported`); `[DETAIL]` lists `<source>: <reason>`. The exit code is unchanged, also under `--strict`. |
| `REMARK_INVALID` | `WARNING` | `devkit_docs.features.remarks.models.errors.RemarkInvalidWarning` | `area --with-remarks`: a remark file of the area is no valid remark and is skipped (`CAP-DOCS-volatile-remarks#remark-reads`). The exit code is that of any other warning (4.4). |
| `DOCS_LIST_STATUS_UNKNOWN` | `NOTICE` | `devkit_docs.base.errors.ListStatusUnknownNotice` | `list --status`: a value no indexed document of the selected kinds (every kind without `KIND`) carries as its shown status (3.6), whatever its history or namespace; `[FIX]` lists the statuses that do occur. The filter still applies and the exit code is unchanged. |
| `DOCS_LIST_AREA_NO_MATCH` | `NOTICE` | `devkit_docs.base.errors.ListAreaNoMatchNotice` | `list --area`: no document the other filters select, historical included, has an area containing the text (`CAP-DOCS-document-lookup#area-without-a-match`); `[FIX]` lists the areas those documents carry. The filter still applies and the exit code is unchanged. |
