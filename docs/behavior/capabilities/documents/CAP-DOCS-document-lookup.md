---
id: CAP-DOCS-document-lookup
title: Document Lookup
summary: "Defines ID lookup, choice selection by scope and path, purpose explanations, citations, UX matrices, Git comparisons and read-only Cypher, decision supersession, Knowledge topics and spellings, browsing, area rollups and active-work and blockers overlays."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/knowledge.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/knowledge.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/active_work.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/blockers.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_changes.py
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_detail.py
created_at: 2026-10-13
---

# [CAP-DOCS-document-lookup] Document Lookup

## 1. Summary

Seven commands give an agent deterministic access to the document index (`CAP-DOCS-document-model`): `devkit docs
resolve` maps documents, rules and knowledge entries to paths, `devkit docs refs` follows the references of one
document, rule or knowledge entry in either direction and, with `--supersedes`, lists a decision's supersession pairs with their
replaced scope. `devkit docs graph` traces paths, lists UX routes, expands evidence, compares snapshots and runs bounded Cypher (3.10).
`devkit docs list` browses documents with filters. `devkit docs knowledge` counts topics and
`devkit docs terms` finds senses by spelling. `devkit docs choices` selects declared passages by subject and applicability. They are the exact-match counterpart of
`devkit docs search` (`CAP-DOCS-document-search`), which ranks by meaning when the ID is not known. The area rollup
(3.8, `ADR-area-rollup`) is a library use case, `AreaRollupUseCase` with `AreaListUseCase`, that the repository
viewer calls (`CAP-VIEW-repository-viewer`); no command prints it (`ADR-cli-leaf-pruning`). The active-work overlay
(3.7) attaches the proposals and specs under way to the documents they target, computed on demand by registered
providers for `devkit docs show`, `list --active-work` and the rollup's `active_work` option only, and the blockers
overlay (3.9) attaches what holds a document up (pending questions, unresolved problems and unfinished dependencies of
the work targeting it, and blocking feedback on it), computed by registered providers for the rollup's `blockers`
option only. The rollup's `with_remarks` option adds the area's volatile remarks with their signals
(`CAP-DOCS-volatile-remarks`). Each call loads the index through the parse memo of `CAP-DOCS-document-model` where the
workspace has one (section 3.4 there), which never changes an argument, output, code or exit status.

Scope: all
Applies: global/intent/documents-in-development

Scope: all
Applies: global/intent/spec-history

## 2. Scope & Boundary

- **In-Scope**: `resolve`, `refs` (`--supersedes` included), `graph`, `list`, `knowledge`, `terms` and `choices`: arguments, options, filters, ordering, paging, text sentinels, JSON
  keys, exit codes and error codes; the active-work overlay's extension point `devkit.docs.active_work`, its document
  matching and `list --active-work`; the blockers overlay's extension point `devkit.docs.blockers` and its document
  matching; the area rollup use cases (`AreaRollupUseCase`, `AreaListUseCase`) with their evidence, active-work,
  blockers and remarks options and the area object they return.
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
  - Computing which work is active and which documents it targets: the provider's owner (devkit-development:
    `CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`).
  - Computing what blocks a unit (envelope hold state, unfinished dependencies, blocking feedback): the provider's
    owner (devkit-development: `CAP-DLV-proposal-planning`).

## 3. Business Rules & Policies

### 3.1 Common

1. **Workspace**: every command takes `-w/--workspace-root` (default: the devkit project containing the current
   directory), `--format text|json` and devkit's output options (`-q`, `-v`, `--strict`), as every `devkit docs`
   command does (`CAP-HARN-command-mount`). Paths in the output MUST be workspace-relative.
2. **Warnings and notices**: The index reports failed scans, omitted files and retained workspace conflicts
   with `DOCS_DOCUMENT_INVALID`. A failed directory scan or entry inspection leaves readable results available.
   The `list` and `choices` commands exclude scan warnings confined to a hidden namespace
   (`CAP-DOCS-namespaces` §3.2). For a visible source under `docs/`, `choices` reports index problems as
   `DOCS_CHOICES_INCOMPLETE` (3.11). An unknown
   `list --status` value is a `DOCS_LIST_STATUS_UNKNOWN` notice and an unmatched `list --area` text a
   `DOCS_LIST_AREA_NO_MATCH` notice (3.4); all go to stderr (under `notices` in JSON).
   They MUST NOT change the exit code, except a warning under `--strict`.
3. **Namespaces ignored for identity**: `resolve`, `refs` (including `--supersedes`), `graph` and `choices` MUST resolve
   IDs repository-wide regardless of namespace. Namespace selection narrows the view in `graph`,
   `choices`, `list` and `search`.

### 3.2 `devkit docs resolve ID...`

1. **Resolved documents**: Prints one `[DOCUMENT: ...]` line per resolved ID, in argument order. An ID argument may
   be an alias (`CAP-DOCS-document-model` section 3.5): the line names the canonical document and adds
   `alias=<alias>`; no notice is emitted.
2. **Resolve errors**: each unresolved or duplicated document, rule or entry ID (including a colliding alias) MUST be reported as an
   error after the lines that did resolve (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`,
   `DOCS_RULE_DUPLICATE`, `DOCS_ENTRY_UNRESOLVED`, `DOCS_ENTRY_DUPLICATE`); the command then exits `2`.
3. **Resolved rules**: WHEN an argument is a rule ID `<document ID>#<slug>` (`CAP-DOCS-document-model` section 3.6),
   `resolve` MUST print one
   `[CAP_RULE: <document ID>#<slug> document=<document ID> document_status= path= line= name=]` line in argument order
   among the `[DOCUMENT: ...]` lines, with the canonical rule ID, the document's own `status` as `document_status`,
   the rule's line and its bold name; a document part written as an alias adds `alias=<alias>`. A rule has no `status`
   of its own here (`ADR-rule-references`).

### 3.3 `devkit docs refs ID`

1. `--direction out` (default) lists the documents ID references; `--direction in` the documents that reference ID.
2. One `[REF: <id> ...]` line per document on the other side, in ID order. `fields` lists where the references are
   (`body` or frontmatter field names, sorted, comma-separated), `count` how many references there are. A document
   argument counts every rule and entry citation of the document as a reference to it.
3. `path=-` and `status=-` mark an ID that no single document declares: a dangling reference, or a duplicated ID.
4. The `proposal` provenance field is not a reference and MUST NOT appear.
5. **Refs errors**: an unresolvable ID argument fails with `DOCS_ID_UNRESOLVED` or `DOCS_ID_DUPLICATE`, and an
   unresolvable rule ID with `DOCS_RULE_UNRESOLVED` or `DOCS_RULE_DUPLICATE` (exit `2`). For entry errors see `CAP-DOCS-document-lookup#entry-lookup-errors`. An alias argument names its
   document.
6. **Aliases**: `--direction in` includes references written with an alias that resolves to the document;
   `--direction out` groups a reference written with an alias under its canonical ID, as one target with the
   references written either way.
7. **Rule refs**: WHEN the argument is a rule ID `<document ID>#<slug>`, `--direction in` MUST list the documents
   whose citations name that rule (the document part its ID or a resolving alias, the fragment exactly the slug) and
   `--direction out` the references written inside the rule's extent, with the same lines, paging and JSON page shape;
   the JSON `id` and `[NEXT_CMD: ...]` carry the canonical rule ID.

### 3.3a `devkit docs refs ID --supersedes`

A decision's frontmatter `supersedes` is decision metadata, not a reference edge (`CAP-DOCS-document-model`), so
`refs` without the flag reports a superseded decision only where the body cites it. `--supersedes` lists the
supersession pairs instead; without it `refs` output is unchanged.

1. **Decision identity**: `refs --supersedes` MUST accept an ADR or PADR ID or alias; a rule ID `<document ID>#<slug>` or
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
   `proposal-decision`, `spec`, `plan`, `tasks`, `reconcile`, `feedback`, `material`, `milestone`, `design`, `domain`,
   `operations`, `invariant`, `knowledge` (default: all).
2. **Filters** (all combine with AND; `list` has no text filter: look up an ID or title text with `devkit docs search`,
   `CAP-DOCS-document-search`):
   - `--topic TEXT`: for knowledge alone, match the exact parent directory after namespace selection
     and before ordering and paging. An unknown valid topic returns an empty page.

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
   - `--history`: include historical documents: files of completed spec bundles and valid returned Adaptive attempts, their feedback aside, done or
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
6. **Entrypoint owner query**: The public read use case of `devkit_docs.features.documents` that the `--file` filter
   of `list` uses MUST return, for a set of workspace-relative paths, the current non-historical documents of the
   selected namespaces whose frontmatter `entrypoints` overlap each path, and the paths no document covers, with the
   same overlap rule as `list --file`.

### Former requests

1. **Former request lookup**: WHEN asked for a retired request, the Host MUST follow unique pickup origins and original aliases, translated aliases, formal handoff provenance and reciprocal return links. Show each attempt separately and use the original ID in disposition history. This joined view leaves exact `resolve`, `refs` and overlay semantics unchanged. Broken or competing links fall under `INV-request-ownership#conflicting-evidence`.

### 3.5 Paging (`refs`, `list`, `choices`, `knowledge`, `terms`)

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
8. **Planning status overlay**: devkit-development registers `spec =
   devkit_spec.features.proposals.services.planning:planning_overlay`: a `draft` proposal whose `plan-<slug>` branch
   exists, locally or fetched, keeps `status=draft` and shows `planning_branch` as source information
   (`CAP-DLV-proposal-planning#discovery-is-dynamic`, `ADR-document-system`).

### 3.7 Active-Work Overlay (`show`, `list --active-work`, the rollup's `active_work`)

1. **Active-work providers**: WHEN `devkit docs show`, `list` given the option `--active-work`, or the area rollup use
   case given its `active_work` option computes active work, devkit-docs MUST call every callable registered in the entry-point group `devkit.docs.active_work`, in entry-point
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

### 3.8 Area Rollup (`AreaRollupUseCase`)

The area rollup is offered as a library use case of `devkit_docs.features.evidence.usecases.area`, not as a command:
`AreaRollupUseCase().execute(root, area, ...)` returns the rollup, whose `to_dict()` is the area object (4.3), and
`AreaListUseCase().execute(root, ...)` returns the areas its unknown-area fix lists. Both take `namespace`,
`all_namespaces` and `read_only` (read the parse memo without writing it); the rollup's opt-in layers are the options
`with_evidence`, `active_work`, `blockers` and `with_remarks`, each off by default.

1. **Area rollup**: WHEN `AreaRollupUseCase` runs for an area, devkit-docs MUST compute the area's rollup from the
   document index of the selected namespaces (`namespace`, `all_namespaces`, else the current directory's, as `list`
   selects; `CAP-DOCS-namespaces`) on that call and MUST NOT write a file, fetch, or create, move or delete a Git ref.
2. **Area membership**: the rollup MUST select as the area's documents every current indexed document whose frontmatter
   `area` equals the given area case-insensitively, and MUST NOT match a substring.
3. **Unknown area**: IF no indexed document of the selected namespaces, historical ones included, has the given
   frontmatter `area`, THEN the rollup MUST raise `DOCS_AREA_UNKNOWN` (`AreaUnknownError`), its fix listing the areas
   those documents carry, the list `AreaListUseCase` returns for the same selection.
4. **Capability rows**: the rollup MUST report each area capability with its status, its rule count, its planned and
   partial rule counts by `CAP-DOCS-contract-evidence#computed-status` and its `entrypoints` count. After the
   capabilities it MUST report each invariant document of the area the same way, without an `entrypoints` count.
5. **Evidence opt-in**: WHERE the `with_evidence` option is set, the rollup MUST add each such row's linked and
   unlinked rule counts from the evidence sources `CAP-DOCS-contract-evidence#evidence-report` runs; without it, the
   rollup MUST run no evidence source and report those counts as `null`. A collection that cannot run adds the warning
   `RULE_EVIDENCE_UNCOLLECTED` and reports those counts as `null`, and an unavailable source adds its
   `EVIDENCE_SOURCE_UNAVAILABLE` warning, as `devkit docs show` does (`CAP-DOCS-contract-evidence` section 4).
6. **Related decisions**: the rollup MUST report every accepted decision with a reference or a parsed outcome trace
   (`CAP-DOCS-document-model#outcome-traces`) whose target is an area document or one of its rules, with the count of
   its traces into the area and how many of those are planned and stale (`CAP-DOCS-document-model#trace-state`), and
   MUST leave out superseded decisions.
7. **Related operations guides**: the rollup MUST report every operations document that an area document lists in
   `related_operations` or that references an area document.
8. **Area active work**: WHERE the `active_work` option is set, the rollup MUST attach active work to every area
   capability and other area document as `CAP-DOCS-document-lookup#active-work-providers` and
   `CAP-DOCS-document-lookup#document-level-matching` define and report each document's work items; without it, the
   rollup MUST NOT call an active-work provider and MUST report `active_work` as `null`.
9. **Area blockers**: WHERE the `blockers` option is set, the rollup MUST report each blocker attached to an area
   document by `CAP-DOCS-document-lookup#blocker-matching` with the area documents it attaches to, and the count of
   distinct blockers attached to at least one area document; without it, the rollup MUST NOT call a blocker provider
   and MUST report the blockers and their count as `null`.
10. **Area notices never fail**: the rollup MUST return the warnings and notices it adds under its `notices` and MUST
   NOT raise for them.
11. **Area remarks**: WHERE the `with_remarks` option is set, the rollup MUST read the area's remarks of the selected
   namespaces (`CAP-DOCS-volatile-remarks#remark-location`, `CAP-DOCS-volatile-remarks#remark-selection`), report each
   with its kind, signals (`CAP-DOCS-volatile-remarks#remark-signals`) and renewals, and count them and the drifted
   ones in the summary, skipping an invalid remark with its `REMARK_INVALID` warning; without it, the rollup MUST read
   no remark file and report those counts as `null`.

Capabilities are reported by ID, the other area documents in kind order (the table of `CAP-DOCS-document-model`), then
ID, and decisions and operations documents by ID. The summary names the area as its first document writes it. The
rollup takes no paging option (`ADR-area-rollup`).

### 3.9 Blockers Overlay (the rollup's `blockers`)

1. **Blocker providers**: WHEN the area rollup use case given its `blockers` option computes blockers, devkit-docs
   MUST call every callable registered in the entry-point group `devkit.docs.blockers`, in entry-point name order
   (then value), as `provider(root, documents)`, and read its result as blocker items, each with an `id`, a `kind`
   (`problem`, `question`, `dependency` or `feedback`), a one-line `summary`, a `source` reference and the
   workspace-relative document `paths` it targets, plus the sources it skipped, each with a reason.
2. **Blocker matching**: devkit-docs MUST attach a blocker to a document only when one of its `paths` equals the
   document's indexed workspace-relative path; one document MAY carry several blockers, ordered by blocker ID, and a
   blocker ID that several providers report is kept once, from the provider loaded first.
3. **No blockers without a provider**: WHILE no provider is registered, the blockers overlay MUST be empty and add no
   notice: devkit-docs reads no work status, envelope, feedback severity or branch for blockers itself.
4. **Blocker provider failure isolation**: IF a blocker provider fails to load, raises or returns a malformed result,
   THEN devkit-docs MUST leave that provider's whole result out, add one `DOCS_OVERLAY_FAILED` warning naming it
   (`extension: <name>`) and still apply the other providers.
5. **Skipped blocker sources reported**: WHEN a blocker provider reports skipped sources, devkit-docs MUST add one
   `DOCS_BLOCKERS_PARTIAL` notice, at the `NOTICE` level, listing each source with its reason.
6. **Blockers are read-only**: computing blockers MUST NOT write a file, fetch, or create, move or delete a Git ref,
   and `show`, `list`, `resolve`, `refs`, `search` and the rules MUST NOT compute them.

devkit-docs collapses whitespace in a blocker's `summary` to single spaces. The provider contract is plain data:
`{"items": [{"id", "kind", "summary", "source", "paths": [<path>, ...]}], "skipped": [{"source", "reason"}]}`; `id`,
`summary` and `source` are nonempty text.

### 3.10 Document graph

1. **Graph discovery**: `docs graph schema` MUST show node labels, relationships, scalar properties, directions,
   selection, syntax, limits and a runnable parameterized example.
2. **Read-only query**: The graph MUST accept only one parsed read-only Cypher statement from the published
   subset, excluding mutation, procedures, extension loading and access to external files or networks.
3. **Bound parameters**: The engine MUST receive named parameter values separately from the statement.
4. **Execution budget**: IF execution exceeds 10 seconds or is interrupted, THEN the command MUST stop the reader
   and exit 2 without partial results.
5. **Bounded traversal**: WHEN paths, detail or query results exceed the record limit (default 50, maximum 500)
   or the 65,536-byte data budget, the command MUST mark the returned sequence of complete records as truncated.
6. **Optional engine**: Ordinary document commands, rules, schema, paths and detail MUST work without GraphQLite.
7. **Graph selection**: The graph MUST apply namespace and history selection after repository-wide resolution,
   omitting filtered endpoints and their edges and defaulting to current documents across all namespaces.
8. **Directed paths**: The graph MUST show distinct paths up to the selected depth (1 to 3) in order of length
   then directed hop keys, ending a branch after a return to a document already on that path.
9. **Rule seed**: WHEN the seed names a rule, the first hop MUST follow `CAP-DOCS-document-lookup#rule-refs`
   with subsequent hops joined by document.
10. **Review summary**: Each hop MUST appear once in authored direction with its count grouped by physical
    source, source rule, relation, target and any unresolved reason, naming each cited target rule and any error of
    that rule.
11. **Citation detail**: WHEN expanding a grouped hop, the graph MUST page every contributing occurrence in
    source order with its written target, field, workspace-relative path, line, column and character span.
12. **Changed evidence**: IF the evidence of a hop changes, THEN detail MUST refuse the handle with exit 2 and
    direct the caller to repeat the traversal.
13. **Cypher rows**: The graph MUST preserve the requested columns, row multiplicity, nulls and explicit ordering
    within the result limit, applying DISTINCT only when requested.
14. **Cypher depth**: The parser MUST require positive literal ordered bounds for directed ranges and reject
    statements whose maximum total hops across all patterns exceed 3.
15. **Engine availability**: IF the optional engine cannot load, THEN query MUST exit 2 with an installation remedy.
16. **Oversized citation**: IF one occurrence exceeds the detail budget, THEN detail MUST mark omitted text,
    retain the source locator and count the item as returned for paging.
17. **Query input**: The parser MUST refuse a statement or JSON parameter object over 8,192 UTF-8 bytes each.
18. **String fidelity**: IF an input string contains an embedded NUL, THEN query MUST reject that parameter or
    indexed graph property before the engine can silently shorten it.
19. **Oversized hop**: IF the hops of one path exceed the full data budget, THEN paths MUST mark the result
    truncated and omit the largest hops, keeping their handle, count, relation, target and rule errors and
    proposal flag so the caller can still open detail.
20. **Change inputs**: The change report MUST compare HEAD with the working tree including eligible untracked
    documents by default or with the selected commit index under `--staged`.
21. **Snapshot isolation**: Each projection MUST read every document, replacement statement and document setting from
    its own captured input.
22. **Snapshot refusal**: IF capture or revalidation cannot list or read an input or detects a changed snapshot, THEN
    the command MUST exit 2 with `DOCS_GRAPH_SNAPSHOT` for read errors or `DOCS_GRAPH_CHANGED` for a changed input
    without a report.
23. **Read isolation**: The command MUST leave files and Git state unchanged.
24. **Relationship changes**: The report MUST order losses of resolution before other semantic changes and list
    location-only moves last.
25. **Repeated citations**: The report MUST count each distinct transition by physical source, source rule, fragment
    and both sides' relation, spelling, endpoint, resolution and supersession semantics.
26. **Snapshot citation detail**: WHEN expanding a transition, the report MUST page each contributing occurrence in
    source order with the field and locator on each applicable side.
27. **Change evidence**: IF the evidence of a change group changes, THEN detail MUST reject the handle with exit 2.
28. **Change report budget**: The report MUST page changes and detail within the existing graph limits, retaining a
    usable handle or source locator for an oversized record.
29. **Comparison membership**: The reader MUST apply the ordinary document walk's eligibility rules to every compared
    input, including exclusion of hidden Markdown files.
30. **Change pairing**: WHEN an unchanged citation changes its derived relation, the report MUST show both relations
    in a single transition.
31. **Comparison namespace**: IF the selected namespace is unknown on either side, THEN the report MUST reject the
    request with `ARGUMENT_INVALID`.
32. **Committable index**: IF the selected index contains any unmerged or intent-to-add entry, even outside
    the document roots, THEN staged comparison MUST exit 2 with `DOCS_GRAPH_SNAPSHOT` without a report.
33. **Interaction views**: The graph MUST derive element-by-action and step-by-element matrices and read-only Cypher interaction links from the same occurrences for the selected view.
34. **Interaction selection**: IF the source or a resolved endpoint falls outside the view, THEN the graph MUST exclude that interaction from both presentations.
35. **Matrix direction**: WHEN a matrix is requested for a UX element, the graph MUST select its authored rows for outgoing traversal or rows targeting it for incoming traversal.
36. **Matrix input**: IF a matrix request names a resolved non-UX seed or an explicit depth, THEN the command MUST exit 2 with `ARGUMENT_INVALID`.
37. **Route distinction**: WHEN summarizing a matrix cell, the graph MUST distinguish routes by physical source, item association, action, step bindings, state transition, destination and capability citations including their fragments and rule errors.
38. **Route count**: WHEN counting a route in a cell, the graph MUST count each contributing row once before paging.
39. **Matrix traceability**: WHEN expanding a route handle, detail MUST page all contributing occurrences in source order with their exact cells and source locations.
40. **Matrix evidence change**: IF any contributing evidence of a route changes, THEN detail MUST reject the handle with exit 2 and `ARGUMENT_INVALID`.
41. **Matrix budget**: WHEN paging matrices or their detail, the graph MUST apply the graph limits with a usable next offset and a handle or source locator for each oversized record.
42. **Engine independence**: Matrix listing and expansion MUST work without the optional Cypher engine.
43. **Path continuation**: WHEN paths remain after a page of ordinary paths, the graph MUST report the exact total
    and the next offset.
44. **Page progress**: WHEN the offset is below the total, a page of ordinary paths MUST contain at least one path.
45. **Hidden history**: WHEN paths have depth 1 and the view omits historical documents joined to the seed by one hop
    in the selected direction, ordinary paths MUST report their count, and text output MUST print the command that
    includes them.
46. **Filtered seed**: IF the selected view omits the seed, THEN the command MUST exit 2 with `ARGUMENT_INVALID` naming
    each filter that omits it and a command without that filter.
47. **Rule-seeded evidence**: WHEN the seed names a rule, the count and detail of a first hop MUST cover only the
    citations that the rule selects.
48. **Single evidence command**: WHEN given a handle from paths, a matrix or a change report, detail MUST page its
    contributing occurrences without the options of the listing.

A loss means a resolved document, rule or entry becomes unresolved.
Resolving a formerly missing or ambiguous document without its cited rule or entry is a change.
Tie breaks use source ID, path, the earlier relation (or later on addition), then compact JSON bytes of
`[source_rule, fragment, before, after]` with each present side encoded as an array in §4.3 field order.
A filtered endpoint removes the occurrence from that view.
An unresolved target alone does not make a comparison fail. Changes run without the optional query engine.
For the capture, pairing and handle derivation see `DESIGN-document-graph-refresh`.

A directed hop key orders the source ID, path and source rule before the relation, target ID or written name,
target path and unresolved reason. A hop handle is `h-` and 16 hexadecimal characters of the SHA-256 digest over that
key, the rule of an incoming rule seed and the occurrences ordered by character span and occurrence ID. An occurrence ID
combines its physical source path, starting offset and ordinal in that document. Matrix handles start with `m-` and
change handles with `c-`. The view is no part of a hop or route handle, because a view shows all citations of a document
pair, or all rows of a route, or none. Detail rebuilds the evidence from Markdown and compares the complete handle.
A handle expires when its citations change in text or position, or when they resolve differently: another target path, rule
error or supersession scope, or another text or line of a matrix step or item. An edit to an unrelated document or an
unrelated commit keeps it valid.
A unique alias selects its owner's physical path even if other files share that owner's canonical ID.
A limit outside 1–500 fails with `ARGUMENT_INVALID`. Graph reads may reuse the index memo without writing it.
No database or handle registry persists across invocations.

### 3.11 Choices by subject

1. **Choice selection**: WHEN a reader selects a feature, subject, invariant, area or namespace, the system MUST
   return each declared applicable passage once per applicability with the current owner, source, scope and basis.
   `ADR-purpose-grouped-docs`
2. **Separate scopes**: The reader MUST distinguish project choices, package additions and proposed direction.
3. **Partial selection**: IF a required owner, source, basis or applicability cannot be resolved, THEN the reader MUST
   report `DOCS_CHOICES_INCOMPLETE` with the source, reason and remedy alongside usable rows.
4. **Current evidence**: WHEN a declaration or passage changes, the next query MUST derive the result from the current sources.
5. **Bounded reading**: WHEN asked for text, the reader MUST return the exact selected passages without unrelated clauses.

6. **Mode explanation**: WHEN a planner supplies a concrete mode, the reader MUST explain each selected
   passage using only compatible declarations and adoptions.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
7. **Combined selection**: WHEN a planner supplies paths, the reader MUST union matching Intent passages
   with the optional feature selection once per subject, physical passage, source scope and applicable scope.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`.
8. **Match evidence**: The reader MUST preserve every distinct selecting reason and its source for
   an explained passage before paging.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`.
9. **Adoption boundary**: The reader MUST keep path matches and purpose links out of adoption,
   refinement authority and reverse consumer derivation.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`.
10. **Purpose explanation**: WHEN explaining an Intent passage, the reader MUST return all reachable
    valid purpose edges independently of the optional graph engine.
    Test: `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`.
11. **Invalid declarations**: IF coverage or ancestry is incomplete, THEN the reader MUST report
    `DOCS_CHOICES_INCOMPLETE` with the affected source, reason and remedy alongside usable results.
    Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
12. **Explanation arguments**: IF a mode or path input violates the interface, THEN the command MUST
    exit 2 with `ARGUMENT_INVALID` before reading documents.
    Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.

A feature contributes its own choices and the passages it adopts. An area adds its features and
the subjects it owns. A package area includes the exact project passage a local choice refines,
even when the project owner and consumer belong to other areas. A subject key belongs to one
root. A matching key in another root implies no adoption. A subject link selects shared choices.
A narrower choice needs a scoped link.
List reverse consumers separately. A capability can supply typed adoptions in
its `invariants` list. An invariant document that declares no choice adds none and is no gap. See `DESIGN-choice-identity` for record keys and passage identity.

A malformed declaration can identify the selected subject through a direct or transitive
adoption link or an exact refinement target. Report that gap even if the declaration omits
its own subject. Respect the named fragment and namespace. A broken fragment can still identify
a subject when the owner declares only one.

Resolve IDs and aliases across the repository before filtering by visibility. A declared ID
takes precedence over aliases. Report a conflict when a visible declaration links to the
selected subject in another package, when its consumer ID is duplicated or when a
visible candidate for an ambiguous target identifies that subject. Neither an invalid scope
nor an unresolved identity grants adoption. Keep independent choices and valid links usable.
A citation or a reverse consumer alone never adds an adoption.

A heading and a rule that select the same text at the same position in one source identify one
passage. A selection within one rule takes its unique rule ID and status, including a planned
marker. A planned document remains planned throughout. A heading spanning different statuses
requires a narrower selection. A derived choice needs exact premises and reasoning. An ambiguous
or invalid claim cannot establish a premise. A planned premise cannot establish a current
choice. Apply the same requirements to every premise in a chain.

A factual citation can cross modes. Prefer shared evidence and evidence in the consuming
mode only for the text they cover at the quoted location. Check evidence from another mode
for each remaining part it claims. Whitespace alone between supported clauses needs no
additional evidence. A cited refinement still needs its parent in the consuming mode. When
a premise fails, report the gap and omit the unsupported choice and its consumer. Citing a source
as evidence alone adds no result or reverse consumer for that source.

A package refinement requires one exact adopted project choice for the subject and applicable mode,
and a statement of the discretion that remains. Keep the project choice when the refinement fails.
Show the local passage for the package when its parent applies. Count an explicit local consumer
only if that feature also adopts the same project passage in that mode. A sibling's adoption
cannot supply it.

The source scope identifies the root of the declaration. The applicable scope identifies the
root and mode where the choice applies. Keep distinct applications of the same passage.
Order rows by subject, source scope, applicable scope, canonical owner, start line, end line and
text before paging. The physical offset breaks ties. Lines are inclusive. Order the full consumer list by subject, source scope,
applicable scope and feature ID. Return both from the same snapshot. An empty complete selection
means no declared match. Independently check omitted links and the authority behind an implication
or local limit against `ADR-human-decision-authority`. A successful lookup grants no authority.

For an explanation, apply the concrete mode to each adoption link. Include shared declarations
and the requested mode. Mark a route through a planned owner as planned evidence. A current refinement
needs a current route to its project parent. Factual premises keep the cross-mode checks above. Path coverage selects
only declared Intent passages that pass the same source, status and basis checks. Each matching
pattern and file contributes evidence. A repeated input adds nothing. For a path-only refinement
identify the qualifying package consumer. With a named feature require that feature's own adoption.

Apply membership before visibility (`CAP-DOCS-namespaces` §§3.2–3.3). For ordinary source files
use the deepest registered directory, otherwise global. Match the entire workspace path.
Each visible application root gets its own project matches. Package declarations apply only
inside that package. For a hidden root return only applicable global matches in global scope
and identify the namespace to request. The named feature retains its own consuming root.

Report incomplete visible declarations that can hide a hit. Diagnose ancestry across the selection
before paging, including every link inside a cycle. Omit broken, ambiguous, disallowed and cyclic
links. Keep the child and the remaining reachable branches. A planned parent is planned evidence
only. A retired parent counts as missing. The page shares ancestors and preserves each link
to a common purpose, regardless of parent mode. These links select no passages.
`DESIGN-choice-identity` explains the locations and ordering.

### 3.12 Knowledge lookup

1. **Topic arguments**: IF `--topic` is supplied with any selection other than knowledge alone, or its value
   violates `CAP-DOCS-document-model#knowledge-names` (including `materials`), THEN list MUST exit 2
   with `ARGUMENT_INVALID`.
2. **Entry locations**: WHEN resolving an entry, resolve MUST return the canonical address, parent ID, path,
   heading line, display name and any alias in argument order.
3. **Entry lookup errors**: IF a resolved document lacks a valid matching key or repeats it, THEN lookup MUST
   report `DOCS_ENTRY_UNRESOLVED` or `DOCS_ENTRY_DUPLICATE` respectively and exit 2.
   Treat the entire suffix after `#` as the lookup key even when it contains Markdown delimiters.
   Retain partial resolve success. Show the glossary for input errors and all declaration lines for collisions.
4. **Entry paging**: WHEN refs targets an entry, it MUST apply §3.3 grouping and paging to
   `CAP-DOCS-document-model#entry-references`, retaining the canonical full address in JSON and continuations.
5. **Knowledge reads**: WHEN an agent runs knowledge or terms, includes knowledge explicitly in list
   or search, or names a knowledge address in resolve, refs or show, devkit-docs MUST write no
   index, catalog, vectors or parse memo, including in overlays and on failure.
   Matching exact-text memo reads remain eligible. Generic loads retain `CAP-DOCS-document-model#memo-writes`.

6. **Knowledge browsing**: WHEN an agent runs knowledge or terms, the command MUST read current sources
   with the namespace selection and defaults of list (`CAP-DOCS-namespaces` §3.3).
7. **Topic overview**: WHEN an agent runs knowledge, the command MUST count standalone pages and glossary
   entries separately for each namespace and topic before paging in namespace then topic order.
8. **Sense lookup**: WHEN an agent runs terms, the command MUST return one row per matching standalone
   page or glossary entry in namespace, topic and canonical address order. Apply an exact topic filter
   before matching a spelling by whole token sequence (`CAP-SRCH-document-search` §3).
9. **Invalid browse selectors**: IF the spelling has no tokens or the supplied topic violates
   `CAP-DOCS-document-model#knowledge-names`, THEN terms MUST exit 2 with `ARGUMENT_INVALID`.
10. **Ambiguous source identity**: IF a selected document ID is duplicated anywhere in the repository or a
    selected key repeats inside its parent, THEN browsing and Knowledge-only search MUST fail before
    emitting rows. Check document IDs first. Report locations and `DOCS_ID_DUPLICATE` or
    `DOCS_ENTRY_DUPLICATE` respectively and exit 2.

A page supplies its title, `terms` and body `Equivalent:` spellings and its summary as meaning.
Each glossary entry supplies the heading name, `Terms:` and `Equivalent:` spellings and its
`Definition:` as meaning, within `CAP-DOCS-document-model#entry-extent`. Ignore comments and fences.
A glossary container and project YAML supply no extra senses. Skip invalid entry headings and
entries missing a definition with `DOCS_DOCUMENT_INVALID`, as for unreadable sources.
Warnings yield exit 1 only under `--strict`. An empty selection succeeds.

Use `devkit docs list knowledge --topic <topic>`. Document rows retain their shape.
For `devkit docs resolve KN-<slug>#<key>` the `KNOWLEDGE_ENTRY` line and JSON record give `id`,
`document`, `path`, `line`, `name` and optional `alias`. Document errors take precedence.

### 3.13 Independent lookup batches

1. **Batch validation**: IF a batch has invalid structure or any request fails a source-independent
   argument check, THEN the command MUST refuse the whole batch with `ARGUMENT_INVALID` and exit 2
   before reading documents.
   Test: `packages/devkit-docs/tests/unit/features/documents/test_batch.py`.
2. **Ordered answers**: WHEN a valid batch can load its workspace, the command MUST return one
   outcome per position in input order starting at 1, including duplicates, empty pages and lookup failures.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
3. **Independent choices**: WHEN batching selections against the same sources, the reader MUST
   preserve each standalone page's ordered passages, requested text, statuses, scopes, bases, match
   reasons, consumers, purposes and visible notices.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
4. **Independent traversals**: WHEN batching ordinary paths on unchanged sources, the graph MUST
   preserve each standalone traversal's direction, visibility, order, handles and page budgets,
   including the oversized-hop fallback.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
5. **Batch diagnostics**: WHEN several requests report the same condition after visibility and
   selection, the command MUST emit one advisory naming exactly the affected positions in order.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
6. **Batch continuation**: WHEN a page has more results, the command MUST give a continuation
   for that request alone using its original selection and next offset.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
7. **Fresh batch**: WHEN a later invocation starts, the reader MUST use current evidence under
   the standalone freshness rules.
   Test: `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`.
8. **Batch exit**: WHEN a batch returns results, the command MUST exit with the highest individual
   exit code under the invocation's strictness setting.
   Test: `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`.

A condition includes its source, reason, severity, code and remedy. Section 3.1 still governs which
index warnings reach each reader. Choices exclude hidden scan failures. Graph paths retain the
repository-wide index warnings of an ordinary traversal. A missing choice owner remains a warning.
Resolution, visibility and unknown namespace errors affect only their own requests. A shared load failure prevents all
answers and uses the ordinary command error envelope.

## 4. Interfaces & Data Contracts

### 4.1 Usage

```bash
devkit docs choices --owner CAP-DLV-adaptive-development --namespace global
devkit docs choices --subject delegation --all-namespaces --text --format json
devkit docs choices --area delivery --limit 0
devkit docs choices --namespace mobile
devkit docs graph schema
devkit docs graph changes --staged --history --namespace global --offset 0 --limit 50 --format json
devkit docs graph paths CAP-DOCS-document-model#outcome-traces --direction in --depth 2
devkit docs graph paths CAP-DOCS-document-model --direction in --limit 50 --offset 50   # the next page
devkit docs graph detail h-8eaf6e86e4d93f09           # the citations behind a listed hop
devkit docs refs ADR-example --supersedes            # the decisions it supersedes, with replaced scope
devkit docs refs ADR-example --supersedes --direction in  # the ADRs superseding it
devkit docs resolve CAP-CORE-search UC-find-docs     # the path of each ID
devkit docs resolve 'CAP-CORE-search#ranking'       # the path and line of one rule
devkit docs refs 'CAP-CORE-search#ranking' --direction in  # who cites that rule
devkit docs refs CAP-CORE-search                      # what it references
devkit docs refs CAP-CORE-search --direction in       # what references it
devkit docs list usecase --status active --area core  # browse
devkit docs knowledge --all-namespaces
devkit docs terms pivot --topic animation
devkit docs list knowledge --topic animation
devkit docs resolve KN-animation-glossary#pivot
devkit docs list capability --file src/engine/        # documents owning a code path
devkit docs list spec --history --all-namespaces      # completed bundles too, every package
devkit docs list milestone --history                 # include done/dropped milestones
devkit docs list feedback --where severity=critical -n 0   # open critical feedback (settled ones are historical)
devkit docs list feedback --status resolved            # resolved feedback, without --history
devkit docs list capability --active-work             # capabilities an active proposal or spec targets
```

`devkit docs choices --batch JSON` and `devkit docs graph paths --batch JSON` accept a nonempty
array of request objects in place of all selection, seed and paging flags. See the
[command reference](../../../reference/development/reference/docs.md#batch-independent-lookups)
for fields, limits and retry examples. Matrix queries remain separate.

For standalone `choices` without paths, supply one of `--owner`, `--subject` and `--area` or select a namespace
explicitly. Add one `--mode KEY` for an explanation. With `--path FILE` (repeatable), supply a mode
and at most one feature owner. Namespace selection follows `list`. Use `--text` to
include exact passage text. Section 3.5 covers `--offset` and `--limit`.

`devkit docs knowledge` and `devkit docs terms [SPELLING] [--topic TOPIC]` accept
`--namespace NAME` or `--all-namespaces` and §3.5 paging. Text prints one `[TOPIC]`
or `[TERM]` row per item. JSON includes `topics` or `terms`, `total`, `offset`, `limit`,
`namespace` and `notices`. Each row includes `namespace` (omitted in text without
registered namespaces) and `topic`. Topic rows add `pages` and `entries`.
Term rows add `address`, `name`, `meaning`, `path` and `line` (ID declaration or entry heading).

### 4.2 Text Output

Each batch block starts with `[REQUEST: position=1]` using its input position. A failure still
has a header. Successful blocks retain ordinary rows, page-local numbering and continuation lines.
Stderr messages include the affected positions, for example `requests=1,3`.

```text
[KNOWLEDGE_ENTRY: KN-animation-glossary#pivot document=KN-animation-glossary path=docs/reference/knowledge/animation/glossary.md line=10 name=Pivot]
[DOCUMENT: UC-find-docs kind=usecase status=active path=docs/behavior/usecases/core/UC-find-docs.md]
[REF: UC-find-docs path=docs/behavior/usecases/core/UC-find-docs.md status=active fields=body,usecases count=2]
[REF: UC-removed path=- status=- fields=body count=1]
[DOCUMENT: SPEC-search kind=spec status=draft path=specs/2026-10/20261002-search/spec.md tasks=1/2 title="Search"]
[DOCUMENT: PROP-search kind=proposal status=draft path=docs/work/proposals/PROP-search/proposal.md task_kind=feature planning_effort=medium dev_effort=medium title="Search"]
[DOCUMENT: FB-slow-sync kind=feedback status=open path=specs/2026-10/feedback/20261013-slow-sync.md severity=critical scope=upstream target="devkit sync" title="Sync blocks"]
[PAGE: total=42 offset=0 limit=20 count=20 next=20 hidden=3]
[NEXT_CMD: uv run devkit docs list spec --limit 20 --offset 20]
[HISTORY_CMD: uv run devkit docs list spec --history]
```

`resolve` prints `[DOCUMENT: <id> kind= status= path=]`, with `alias=<alias>` appended when the argument was an
alias, and for a rule ID
`[CAP_RULE: <document ID>#<slug> document=<document ID> document_status= path= line= name=]` for a rule of either kind
that has rules, with `alias=<alias>` appended
when the document part was an alias; `list` prints
`[DOCUMENT: <id> kind= status= path= [overlay fields] tasks= task_kind= planning_effort= dev_effort= severity= scope= target= namespace= title=]`, `tasks=` only on spec lines, `task_kind=`, `planning_effort=` and `dev_effort=` only on proposal lines, `severity=`, `scope=` and
`target=` only on feedback lines, `namespace=` only with registered namespaces, and the overlay fields (3.6), such as
`planning_branch=`, only on documents an overlay names; with `--active-work` only, `active_work=<work IDs>` follows the
overlay fields. Values follow devkit's sentinel conventions: `-` for empty, `yes`/`no` for booleans, a JSON
string when the value holds whitespace, quotes, brackets, `=` or a backslash.

`refs --supersedes` prints `[REF: <id> path= status= scope=whole|partial line= text=]` per pair, then the page lines.

`choices` prints one `[CHOICE: ...]` per passage on the page, then one `[CONSUMER: ...]` per
consumer across the selection, then the page lines. In an explanation each choice is followed by
its `[MATCH: ...]` facts with a one-based page row. `[PURPOSE: ...]` facts precede consumers.

### 4.3 JSON Keys (`--format json`)

Batch JSON contains `results`, `errors` and `notices`. Each result gives `position`, `exit_code`
and `data` (the standalone payload without `notices`, or null for a failure). Each collected
advisory adds a `positions` array. Collection preserves first occurrence order.

| Command | Keys |
| --- | --- |
| `resolve` | `documents` (document records: `id`, `kind`, `path`, `status`, `title`, `area`, `summary`, plus `alias`: the alias argument, `null` for a declared ID), `rules` (one per rule ID argument: `id` the canonical rule ID, `document`, `slug`, `name`, `path`, `line`, `document_status`, `alias`), `entries` for entry requests (`id`, `document`, `path`, `line`, `name`, optional `alias`), `errors` (advisory objects), `notices` |
| `refs` | `id` (the canonical document, rule or entry ID), `direction`, `total`, `offset`, `limit`, `items` (`id`, `path`, `status`, `references`: `target`, `source`, `path`, `field`, `line`, `column`, `bracket`, `rule`, `entry`; a rule marker yields no reference), `notices`; `path` and `status` are `null` for an ID no single document declares; with `--supersedes`, also `supersedes: true` and `items` (`id`, `path`, `status`, `scope`, `line`, `text`) |
| `graph paths` | `hops` (`handle`, `count`, `source`, `source_path`, `source_rule`, `relation`, `target`, `target_path`, `fragments`: `fragment`, `count`, `rule_error`, `reason`, `proposed`; a key without a value is left out), `paths` (lists of handles), `total` (paths), `offset`, `limit`, `next`, `truncated`, `hidden` (depth 1 only), `notices` |
| `graph changes` | `before_id`, `after_id`, `staged`, `namespace`, `history`, `groups`, `total`, `offset`, `limit`, `next`, `truncated`, `notices` |
| `graph detail` | `occurrences`, `total`, `offset`, `limit`, `next`, `truncated`, `notices`; for a change also the five input keys of `graph changes` and `handle`; for a matrix route also `matrix`, `seed`, `direction` and `handle` |
| `AreaRollupUseCase` (`AreaRollup.to_dict()`, no command) | `area`, `summary` (`caps`, `active`, `planned`, `rules`, `planned_rules`, `partial_rules`, `invariants`, `invariant_rules`, `planned_invariant_rules`, `partial_invariant_rules`, `docs`, `adrs`, `ops`, `blockers`, `remarks`, `drifted`), `capabilities` (`id`, `status`, `path`, `rules`, `planned`, `partial`, `linked`, `unlinked`, `entrypoints`, `active_work`), `invariants` (the same keys without `entrypoints`), `documents` (`id`, `kind`, `status`, `path`, `active_work`), `decisions` (`id`, `status`, `path`, `traces`, `planned_traces`, `stale_traces`), `operations` (`id`, `status`, `path`), `blockers`, `remarks`, `notices`; `caps` to `partial_rules` count capabilities only, and an invariant document also stays in `documents`; `linked` and `unlinked` are `null` without `with_evidence`, `active_work` is `null` without `active_work`, else a list of `{"id", "kind", "status", "ref", "via"}`; `summary.blockers` and `blockers` are `null` without `blockers`, else the count and a list of `{"id", "kind", "summary", "source", "documents"}` ordered by ID, `documents` the area document IDs the blocker attaches to; `summary.remarks`, `summary.drifted` and `remarks` are `null` without `with_remarks`, else the counts and a list of `{"id", "kind", "signals", "renewals", "path"}` in remark ID order |
| `choices` | `total`, `offset`, `limit`, `items` (`subject`, `source_scope`, `applicable_scope`, `owner`, `path`, `start_line`, `end_line`, `basis`, `status`, `source_link` and, with `--text`, `text`, with `--mode`, `reasons`), with `--mode`, `purposes`, `consumers` (`subject`, `source_scope`, `applicable_scope`, `owner`), `notices` |
| `list` | `total`, `hidden` (the page line's `hidden`), `offset`, `limit`, `namespace` (the selection, `null` for every namespace), `documents` (document records plus `namespace`, `historical` (`true` for a document historical by `CAP-DOCS-document-model#historical-documents` or `CAP-DOCS-document-model#terminal-statuses`), `tasks` (spec records); proposal records also `task_kind`, `planning_effort`, `dev_effort`; feedback records also `severity`, `scope`, `target`; a key without a value is left out; the fields of a status overlay (3.6), its `status` replacing the declared one; with `--active-work` only, `active_work`: a list of `{"id", "kind", "status", "ref", "via"}`, `ref` `null` for the current checkout), `notices` |

On ordinary paths, text prints the facts equal on every hop of a page once in `[SHARED]`, then one `[HOP]` per hop with
its full handle and local ordinal. `rules` lists the resolved target rules, with `-` for citations of the whole document.
With a `reason` it lists the rules as written. Each failed rule has a `[RULE_ERROR: <ordinal> fragment= error= count=]` line.
For knowledge targets, text uses `entries` and JSON uses `fragments`. A failed entry retains the
resolved target and path. Report `reason` as `missing`, `invalid` or `ambiguous` in paths, changes
and detail. When the parent itself disappears, report a lost target even if the entry was already
missing. Cypher keeps the canonical document endpoint and `fragment` for a failed entry.
Knowledge links keep `rule_error` clear.

Per-rule counts of
resolved rules appear in JSON only, where an entry without `fragment` cites the whole document. `[PATH]` lines name the
ordinals above depth 1. A repeated physical path appears once unless the same ID has multiple paths on the page.
`[SUMMARY]` and `[PAGE]` follow, with `hidden=` at depth 1, then any `[NEXT_CMD]` and `[HISTORY_CMD]`.
A page holds each hop that its paths use. An omitted hop carries `handle`, `count`, `relation`, `proposed`, `omitted` and
any `reason` and distinct `rule_errors`. `next` is an offset or null.
Graph schema lists labels, relationship types, scalar properties, grammar, examples and limits.
Query returns `columns` and `rows`. All graph data commands report `truncated`.

#### UX route matrices

Use `graph paths ID --matrix element-action|step-element` on one visible UX document.
The default `--direction out` selects its own interactions. Use `in` for interactions targeting it.
Omit `--depth`. The defaults are `--offset 0` and `--limit 50` (1–500). Both commands use the
graph byte limit. The listing accepts the usual namespace and history selection.

- Element/action orders by source ID, path and display trigger.
- Step/element orders first by use case ID, step key and path, then by source and trigger. Show physical paths on ambiguous step or endpoint labels before paging. Each distinct
  step gets one entry per route. The other coordinates are `global`, `absent` and `unresolved`.
  A partially resolved row can appear under both a step and the unresolved coordinate.
- Within a coordinate, compare item, step bindings, global classification and reason, From, To, destination
  and ordered capability citations. Distinct feedback contributes to the same count when these facts agree.
- Successful item keys named `absent` or `invalid` use the full selector spelling, such as `{item:absent}`.
- Text gives the seed and direction in `[MATRIX]`, common fields in `[SHARED]` and one `[ROUTE]` per
  group. The seed implies the outgoing source or incoming target. A coordinate equal to the step list
  represents both. Follow a full handle with `graph detail HANDLE`.
- Detail prints `[OCCURRENCE]` with source and cells, then applicable `[ITEM]`, `[STEP]`, `[TARGET_BINDING]`
  and `[CAPABILITY]` facts. Both commands emit `[SUMMARY]`, `[PAGE]` and, for another page, `[NEXT_CMD]`.
- JSON includes `matrix`, `seed`, `direction`, `total`, `offset`, `limit`, `next` (offset or null),
  `truncated` and `notices`. Each entry of `routes` has `handle`, `count`, `source`, `path`, `trigger`,
  `item`, `steps`, `from`, `to`, `target`, `capabilities` and, for step/element, `coordinate`.
  Detail returns `handle` and `occurrences` instead. Each occurrence has `source`, `path`, `line`, `start`,
  `end`, `occurrence`, `cells`, `trigger`, `global_reason` and bindings in `item`, `steps`, `target` and
  `capabilities`. Bindings preserve `written` with nullable `id`, `path`, `key`, `reason`, `line`, `text`,
  `fragment` and `rule_error`. An oversized entry sets `omitted` and keeps only the handle and count or
  the path, line and span. Advance using `next`.
- A handle binds matrix, physical seed, direction, coordinate and all contributing evidence,
  including resolved item and step text. For `ARGUMENT_INVALID` after edits, repeat the listing.
  Content comes from the same texts as the index on each read.
  See `DESIGN-document-interactions` for identity and token derivation.

#### Interaction query vocabulary

Schema exposes `matrices` (`[MATRICES]` in text) and scalar properties per label and relationship.
A content query adds `Document-[:HAS_INTERACTION]->Interaction`. The interaction carries `source`, `path`,
`line`, `start`, `end`, `occurrence`, display `trigger`, seven cells (`trigger_cell`, `step`, `from`, `to`,
`target`, `capability`, `feedback`) and `item_reason`, `step_reason`, `global_reason`, `target_reason`,
`capability_reason`. Follow `ON_ITEM` to a ContentItem or `SERVES` to a Step. Both expose owner `id`,
`path`, `key`, `line` and `text`. Follow `TARGETS` and `USES_CAPABILITY` to UX and capability documents.
All five relationships expose `occurrence` and `written`. Capability links add `fragment` and `rule_error`.
Unresolved bindings have no outgoing link. Use `OPTIONAL MATCH` to retain those rows.

#### Change groups and occurrences

`graph changes` accepts `--staged`, `--history`, `--namespace NAME`, `--offset N` and `--limit N`. A change handle
names its side, history flag and namespace, so `graph detail HANDLE` rebuilds the group without them.
Text rows use `[CHANGE]`, or `[OCCURRENCE]` in detail, with `before_` and `after_` prefixes, then `[SUMMARY]`,
`[PAGE]` and an optional `[NEXT_CMD]`. The summary identifies both snapshots, the view and truncation. Citation text in
detail leaves out empty fields, `occurrence` and a false `proposed`.

Each ordinary JSON group carries `kind`, `count`, `handle`, `source`, `source_path`, `source_rule`, `fragment`, `before` and `after`.
Each side is null when absent or gives `relation`, `written`, `target`, `target_path`, `reason`, `rule_error`, `scope`,
`proposed` and `statement`. Each occurrence gives `source`, `source_rule`, `fragment`, `source_path` and sides with the additional `occurrence`,
`field`, `line`, `column`, `start`, `end` and `statement_line`. An oversized row has `omitted: true` and retains
`kind`, `handle` and `count` for groups or `source_path` and the field, line, column and span per available side for occurrences.
Omissions set `truncated` and count toward the next offset. A view or locator that cannot fit even after
omission raises `ARGUMENT_INVALID`. The byte limit covers graph data, excluding index diagnostics.

### 4.4 Exit Codes

Successful lookups exit `0`. Argument errors, unavailable graph engines, failed graph queries and
unverifiable comparisons exit `2`. An unresolved or duplicated document, rule or entry ID also exits `2` outside
`choices`. In `choices`, a valid owner key that cannot be resolved gives a warning.
Warnings exit `0` (`1` under `--strict`). Notices always exit `0`.

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `DOCS_CHOICES_INCOMPLETE` | `WARNING` | `devkit_docs.base.errors.ChoicesIncompleteWarning` | `choices` cannot verify a source, owner, passage, adoption, scope, basis, path declaration or purpose link. Restore access to the reported source or repair missing, conflicting, ambiguous or cyclic links. |
| `DOCS_GRAPH_SNAPSHOT` | `ERROR` | `AdvisoryError` | Capture or revalidation failed. Repair access, resolve conflicts and stage or remove any intent-to-add entries before retrying. |
| `DOCS_GRAPH_CHANGED` | `ERROR` | `AdvisoryError` | Inputs changed during comparison. Retry once they are stable. |
| `CONFIG_INVALID` | `ERROR` | `ConfigError` | A captured project configuration is malformed TOML. Repair the indicated snapshot. |
| `DOCS_GRAPH_ENGINE` | `ERROR` | `AdvisoryError` | The engine could not load or execute the query. |
| `DOCS_GRAPH_TIMEOUT` | `ERROR` | `AdvisoryError` | Query execution exceeded its deadline or was interrupted. |
| `DOCS_ID_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedIdError` | No document declares the ID. |
| `DOCS_ID_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateIdError` | More than one document declares the ID; `[TARGET]` lists them. |
| `DOCS_ENTRY_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedEntryError` | Missing or malformed key in the resolved document. |
| `DOCS_ENTRY_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateEntryError` | The resolved glossary declares a key more than once. |
| `DOCS_RULE_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.UnresolvedRuleError` | `resolve`, `refs`, `graph paths`: a rule ID whose fragment is not a valid slug or names no rule of the resolved capability. |
| `DOCS_RULE_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `devkit_docs.base.errors.DuplicateRuleError` | `resolve`, `refs`, `graph paths`: several rules of the document share the slug; `[TARGET]` lists their lines. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `DocumentInvalidWarning` | Outside `choices`, the index reports a directory or entry it cannot inspect under `docs/` or `specs/`. It also reports and omits unreadable files and files with malformed frontmatter. A missing optional root produces no warning. A `refs` that then fails (`DOCS_ID_UNRESOLVED`) still reports these warnings, before the error in text and under `notices` of `{"error": ...}` in JSON. A parseable workspace with conflicting records, an unregistered namespace or an identity collision remains indexed and visible for repair. |
| `DOCS_AREA_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.AreaUnknownError` | `AreaRollupUseCase` raises it: no document of the selected namespaces, historical ones included, has the frontmatter `area` given (`CAP-DOCS-document-lookup#unknown-area`); its fix lists the areas those documents carry. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | Invalid batch structure, a repeated batch flag, an outer selector with a batch, a tokenless spelling, invalid topic or topic used with other list kinds, invalid or competing choice seeds, an invalid mode, path or selector combination, a choice query without a seed, path or explicit namespace selection, an invalid graph request or stale handle, a rule ID or non-decision ID with `refs --supersedes`; a negative `--limit` or `--offset`; a `--where` item without `=`, field or value; an unknown `--namespace`, or `--namespace` combined with `--all-namespaces` (`list`; the same `namespace` and `all_namespaces` values given to the area use cases). |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `list` or graph data commands: a malformed `[tool.docs]` table, namespaces included (`CAP-DOCS-namespaces`). |
| `DOCS_ENTRYPOINTS_PATH_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.EntrypointsPathError` | `list --file`: the path breaks the entrypoint path contract (`CAP-TRACE-code-entrypoints`). |
| `DOCS_OVERLAY_FAILED` | `WARNING` | `devkit_docs.base.errors.OverlayFailedWarning` | `list`: a `devkit.docs.status_overlay` extension failed to load, raised, returned a malformed result, named a field that is no lower-case identifier or set a reserved field (3.6); `list --active-work`, `show` and the area rollup's `active_work` option: a `devkit.docs.active_work` provider failed to load, raised or returned a malformed result (`CAP-DOCS-document-lookup#provider-failure-isolation`); the area rollup's `blockers` option: a `devkit.docs.blockers` provider failed to load, raised or returned a malformed result (`CAP-DOCS-document-lookup#blocker-provider-failure-isolation`). Its result is left out and the detail names it (`extension: <name>`). A command's exit code is that of any other warning (4.4); the rollup returns it under `notices`. |
| `DOCS_ACTIVE_WORK_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.ActiveWorkPartialNotice` | `list --active-work`, `show` and the area rollup's `active_work` option: a provider skipped sources (`CAP-DOCS-document-lookup#skipped-sources-reported`); `[DETAIL]` lists `<source>: <reason>`. A command's exit code is unchanged, also under `--strict`. |
| `DOCS_BLOCKERS_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.BlockersPartialNotice` | The area rollup's `blockers` option: a blocker provider skipped sources (`CAP-DOCS-document-lookup#skipped-blocker-sources-reported`); `[DETAIL]` lists `<source>: <reason>`. The rollup returns it under `notices`. |
| `REMARK_INVALID` | `WARNING` | `devkit_docs.features.remarks.models.errors.RemarkInvalidWarning` | The area rollup's `with_remarks` option: a remark file of the area is no valid remark and is skipped (`CAP-DOCS-volatile-remarks#remark-reads`). The rollup returns it under `notices`. |
| `DOCS_LIST_STATUS_UNKNOWN` | `NOTICE` | `devkit_docs.base.errors.ListStatusUnknownNotice` | `list --status`: a value no indexed document of the selected kinds (every kind without `KIND`) carries as its shown status (3.6), whatever its history or namespace; `[FIX]` lists the statuses that do occur. The filter still applies and the exit code is unchanged. |
| `DOCS_LIST_AREA_NO_MATCH` | `NOTICE` | `devkit_docs.base.errors.ListAreaNoMatchNotice` | `list --area`: no document the other filters select, historical included, has an area containing the text (`CAP-DOCS-document-lookup#area-without-a-match`); `[FIX]` lists the areas those documents carry. The filter still applies and the exit code is unchanged. |
