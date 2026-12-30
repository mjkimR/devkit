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

Agents use `devkit docs` for deterministic index lookups. For ranking by meaning use `devkit docs search`
(`CAP-DOCS-document-search`). Each call uses the workspace parse memo when available without changing arguments,
output, codes or exit status (`CAP-DOCS-document-model` §3.4).

The viewer (`CAP-VIEW-repository-viewer`) calls the library's area rollup (§3.8, `ADR-area-rollup`). No CLI
command prints it (`ADR-cli-leaf-pruning`). Providers attach active proposals and specs on demand (§3.7) and, for
the rollup alone, pending questions, unresolved problems, unfinished dependencies of targeted work and blocking
feedback (§3.9). The rollup can add volatile remarks and signals (`CAP-DOCS-volatile-remarks`).

Scope: all
Applies: global/intent/documents-in-development

Scope: all
Applies: global/intent/spec-history

## 2. Scope & Boundary

- **In-Scope**: `resolve`, `refs` (including `--supersedes`), `graph`, `list`, `knowledge`, `terms` and
  `choices`. Covers arguments, options, filters, order, paging, text sentinels, JSON keys, exit and error codes.
  Includes `devkit.docs.active_work` and `devkit.docs.blockers` matching, `list --active-work`,
  `AreaRollupUseCase`, `AreaListUseCase`, their options and area object.
- **Out-of-Scope** (Non-Goals):
  - Semantic ranking (`CAP-DOCS-document-search`), per-rule tests (`devkit docs evidence`), computed status and
    rule lookup (`devkit docs show`, `CAP-DOCS-contract-evidence`).
  - Namespace membership and defaults (`CAP-DOCS-namespaces`), reference validation (`RULE-document-reference`,
    `CAP-GOV-spec-rules`).
  - `list` per-kind filters (`--with-usecase`, `--with-cap`) and `--sort`. Reconsider if agents repeatedly join
    `refs` and `list` manually. Use generic filters and `--where` for proposal priority and size or feedback
    severity, scope and kind. Whole values only, no comparison operators, substrings or patterns in `--where`.
  - devkit-development providers determine active work and targets (`CAP-DLV-proposal-planning`,
    `CAP-DLV-spec-bundles`) and unit blockers from envelope holds, unfinished dependencies and blocking feedback
    (`CAP-DLV-proposal-planning`).

## 3. Business Rules & Policies

### 3.1 Common

1. **Workspace**: Every command accepts `-w/--workspace-root` (default project containing the current directory),
   `--format text|json`, `-q`, `-v`, `--strict` (`CAP-HARN-command-mount`). Output paths MUST be
   workspace-relative.
2. **Warnings and notices**: The index reports scan failures, omissions and retained workspace conflicts as
   `DOCS_DOCUMENT_INVALID`. Failed directory scans or entry inspections preserve readable results. `list` and
   `choices` suppress scan warnings confined to hidden namespaces (`CAP-DOCS-namespaces` §3.2). For visible
   `docs/` sources `choices` uses `DOCS_CHOICES_INCOMPLETE` (§3.11). Unknown `list --status` and unmatched
   `list --area` yield `DOCS_LIST_STATUS_UNKNOWN` and `DOCS_LIST_AREA_NO_MATCH` notices respectively (§3.4). All
   go to stderr (JSON `notices`) and MUST NOT affect exit except warnings under `--strict`.
3. **Namespaces ignored for identity**: `resolve`, `refs` (including `--supersedes`), `graph` and `choices` MUST resolve
   IDs repository-wide regardless of namespace. Namespace selection narrows the view in `graph`,
   `choices`, `list` and `search`.

### 3.2 `devkit docs resolve ID...`

1. **Resolved documents**: `resolve` MUST print one `[DOCUMENT: ...]` per resolved document ID in argument
   order. Aliases add `alias=<alias>` to the canonical row without notice (`CAP-DOCS-document-model` §3.5).
2. **Resolve errors**: After successes report each unresolved or duplicate ID (alias collisions included) as
   `DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE`,
   `DOCS_ENTRY_UNRESOLVED` or `DOCS_ENTRY_DUPLICATE`. `resolve` MUST then exit `2`.
3. **Resolved rules**: WHEN given `<document ID>#<slug>` (`CAP-DOCS-document-model` §3.6), `resolve` MUST
   print one `[CAP_RULE: ...]` line per resolved rule argument among `[DOCUMENT: ...]` lines in argument order.
   Each rule line gives canonical rule ID,
   document ID, declared `status` as `document_status`, path, line, bold name and any document `alias=<alias>`. Rules have no
   own `status` here (`ADR-rule-references`).

### 3.3 `devkit docs refs ID`

1. `--direction out` (default) lists cited documents, `--direction in` citing documents.
2. One `[REF: <id> ...]` per counterpart in ID order. `fields` lists `body` or frontmatter names, sorted and
   comma-separated. `count` includes all references, including rule and entry citations for document arguments.
3. Dangling or duplicate IDs show `path=-` and `status=-`.
4. `proposal` provenance is excluded from references and MUST NOT appear.
5. **Refs errors**: Aliases select their document. Lookup errors exit `2` with `DOCS_ID_UNRESOLVED`,
   `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED` or `DOCS_RULE_DUPLICATE`. See
   `CAP-DOCS-document-lookup#entry-lookup-errors` for entries.
6. **Aliases**: `--direction in` includes resolving aliases. `--direction out` groups them with references to
   the canonical ID under that ID.
7. **Rule refs**: WHEN given `<document ID>#<slug>`, `--direction in` MUST list documents citing the exact slug
   via ID or resolving alias, `--direction out` references within the rule's extent. Keep ordinary lines, paging
   and JSON page shape. JSON `id` and `[NEXT_CMD: ...]` use the canonical rule ID.

### 3.3a `devkit docs refs ID --supersedes`

`supersedes` is metadata (`CAP-DOCS-document-model`). Ordinary `refs` reports superseded decisions only for body
citations. `--supersedes` lists supersession pairs instead.

1. **Decision identity**: `refs --supersedes` MUST accept ADR and PADR IDs or aliases. Rule IDs and other kinds
   yield `ARGUMENT_INVALID` (exit `2`, fix "Pass an ADR or PADR ID or alias"). Ordinary unresolved and duplicate
   errors apply.
2. **Both directions**: `--direction out` MUST list each `supersedes` entry, `--direction in` each ADR
   superseding ID. Emit one `[REF: <id> path= status= scope= line= text=]` per pair in canonical ID order with
   ordinary `[PAGE: ...]` and `[NEXT_CMD: ...]` repeating `--supersedes`.
3. **Scope**: a pair MUST carry `scope=whole` when its earlier ADR is `superseded` and `superseded_by` names the
   later decision, else `scope=partial`.
4. **Source text**: `line` and `text` MUST identify the later decision's statement with markup (`-` if absent,
   JSON `null`). Missing or duplicate IDs show `path=-` and `status=-`. The index and `refs` graph stay
   unchanged.

### 3.4 `devkit docs list [KIND]...`

1. **Kinds**: `KIND...` restricts to `capability`, `usecase`, `ux`, `architecture`, `decision`, `proposal`,
   `proposal-decision`, `spec`, `plan`, `tasks`, `reconcile`, `feedback`, `material`, `milestone`, `design`, `domain`,
   `operations`, `invariant`, `knowledge` (default: all).
2. **Filters** (AND, no text filter, use `devkit docs search` for IDs or titles, `CAP-DOCS-document-search`):
   - `--topic TEXT` matches the exact Knowledge parent directory after namespace selection, before sorting and
     paging. Knowledge only. Valid unknown topics return an empty page.
   - `--status/-s a,b` matches comma-separated shown statuses (§3.6) case-insensitively regardless of history.
     Projects can override template vocabularies. Accept all values, filtering even on unused statuses (empty
     page if none match). One `DOCS_LIST_STATUS_UNKNOWN` notice names all values absent across selected kinds
     (default all), namespaces and history, listing observed statuses in `[FIX]` (`SPEC-list-unknown-status`).
   - `--area/-a TEXT` matches frontmatter `area` by case-insensitive substring. No match adds a notice
     (`CAP-DOCS-document-lookup#area-without-a-match`).
   - Each `--where FIELD=VALUE[,VALUE...]` must match at least one of its values. Frontmatter `FIELD` names
     are case-sensitive. Compare trimmed values case-insensitively to scalar text or any scalar list element
     (booleans `true`/`false`, dates and timestamps ISO 8601). Missing fields, `null` and mappings never match.
     Missing `=`, field or value MUST raise `ARGUMENT_INVALID` (exit `2`, empty stdout).
   - `--history` includes completed spec bundles and valid returned Adaptive attempts except their feedback,
     done/dropped milestones and terminal documents (feedback `resolved`, `promoted`, `dismissed`, `forwarded`,
     decisions `superseded`, proposals `rejected`, Living Spec `retired`,
     `CAP-DOCS-document-model#historical-documents`, `CAP-DOCS-document-model#terminal-statuses`). Default hiding
     applies to all kinds, including feedback alone or with specs (`ADR-terminal-statuses-are-historical`).
     Historical IDs still resolve and support incoming membership queries.
   - `--file PATH` matches overlapping frontmatter `entrypoints` by whole case-sensitive segments (equal, below
     PATH or a containing directory, `CAP-TRACE-code-entrypoints`). Workspace-relative paths need not exist.
     Invalid paths (absolute, glob, `..` segment) MUST raise `DOCS_ENTRYPOINTS_PATH_INVALID` before any document
     read (exit `2`). Only capabilities, use cases and canonical DESIGN declare `entrypoints`, excluding
     DOMAIN/OPS.
   - `--namespace NAME` / `--all-namespaces` select namespaces (`CAP-DOCS-namespaces`). Without either, use
     the current directory's namespace plus global documents.
   - `--active-work` requires an attached item (`CAP-DOCS-document-lookup#list-opt-in`).
3. **Order**: kind order (the table of `CAP-DOCS-document-model`), then, for feedback, `severity` (`critical`,
   `blocked`, `workaround`, `noise`, then any other or missing value, case-insensitive), then ID, then path.
4. **Line fields**: `kind`, `status`, `path`, overlay fields (§3.6), then comma-separated work IDs in
   `active_work` only with `--active-work` (§3.7). Only specs show `tasks` (devkit checklist counts
   `<checked>/<total>` from adjacent `tasks.md`, `-` if missing). Only proposals add `task_kind`, `planning_effort` and
   `dev_effort`. Only feedback adds `severity`, `scope` and `target`. Both use `-` for absent fields. Finish with
   `namespace` only in workspaces with registered namespaces, then `title`.

5. **Area without a match**: IF no area contains nonempty `--area` among documents passing other filters
   (`KIND`, `--status`, `--where`, `--file`, namespace, including history), THEN `list` MUST add one
   `DOCS_LIST_AREA_NO_MATCH` naming the text and listing sorted distinct nonempty areas in `[FIX]`
   (`SPEC-docs-list-area-notice`). Filtering yields an empty page without changing exit even under `--strict`.
   Hidden historical matches count in `hidden` and prevent the notice.
6. **Entrypoint owner query**: For workspace-relative paths the public `devkit_docs.features.documents` read use
   case behind `list --file` MUST return current nonhistorical documents in selected namespaces per path using
   identical frontmatter `entrypoints` overlap, plus uncovered paths.

### Former requests

1. **Former request lookup**: WHEN asked for a retired request, the Host MUST trace unique pickup origins,
   original and translated aliases, formal handoff provenance and reciprocal returns. Show attempts separately
   and use the original ID in disposition history. Preserve exact `resolve`, `refs` and overlay semantics. Apply
   `INV-request-ownership#conflicting-evidence` to broken or competing links.

### 3.5 Paging (`refs`, `list`, `choices`, `knowledge`, `terms`)

1. `--limit/-n` defaults to `20` (`0` for all), `--offset` to `0`. Negative values MUST raise
   `ARGUMENT_INVALID`.
2. After results print `[PAGE: total= offset= limit= count= next=]` with next offset or `-`. `list` appends
   `hidden=<n>` counting otherwise matching historical omissions (`0` with `--history` or `--status`).
3. For more results print `[NEXT_CMD: uv run devkit docs ...]` with `--limit` and next `--offset`.
4. For positive `hidden`, `list` ends with `[HISTORY_CMD: uv run devkit docs list ... --history]` including
   nondefault `--limit`. Both commands retain supplied `-w` and filters including `--active-work` and each
   `--where` verbatim in order.

### 3.6 Status Overlays (`list`)

1. **Registration**: `list` MUST call all `devkit.docs.status_overlay` entry points in name then value order as
   `overlay(root, documents)` returning `{document ID: {field: text}}`.
2. **Shown status**: WHERE an overlay sets `status`, `list` MUST use it for display, `--status` and
   `DOCS_LIST_STATUS_UNKNOWN` (§3.4).
3. **Extra fields**: `list` MUST append other overlay fields after `path` and include them in JSON.
4. **Precedence**: For each document and field the last overlay setting it MUST win.
5. **Reserved fields**: Overlays MAY set `status` but MUST NOT set other `list` fields
   including `id`, `kind`, `path`, `title`, `area`,
   `summary`, `namespace`, `historical`, `tasks`, `active_work` (§3.7, even without `--active-work`), proposal or
   feedback fields.
6. **Failure isolation**: IF loading, calling or reading fails, the result fails to map document IDs to
   text-field mappings, or a field is reserved or violates `[a-z][a-z0-9_]*`, THEN `list` MUST discard that
   entire overlay, warn once with `DOCS_OVERLAY_FAILED` (`extension: <name>`, §4.4) and apply other overlays.
7. **Display only**: Overlays MUST NOT write documents. `resolve`, `refs`, `search`, rules and `list` without
   overlays use declared status.
8. **Planning status overlay**: devkit-development registers `spec =
   devkit_spec.features.proposals.services.planning:planning_overlay`: a `draft` proposal whose `plan-<slug>` branch
   exists, locally or fetched, keeps `status=draft` and shows `planning_branch` as source information
   (`CAP-DLV-proposal-planning#discovery-is-dynamic`, `ADR-document-system`).

### 3.7 Active-Work Overlay (`show`, `list --active-work`, the rollup's `active_work`)

1. **Active-work providers**: For `devkit docs show`, `list --active-work` or rollup `active_work`, devkit-docs
   MUST call all `devkit.docs.active_work` entry points in name then value order as `provider(root, documents)`.
   Results give skipped sources with reasons and items with work `id`, `kind` (`proposal` or `spec`), `status`,
   branch `ref` (none for current checkout) and workspace-relative document `paths` each with `via` (`targets`,
   `reconcile` or `owns`).
2. **Document-level matching**: Work `paths` MUST match exact indexed workspace-relative document paths.
   Directories, absent paths and rule fragments never match. Each document MAY carry multiple items sorted by
   work ID then `ref`. Keep each work ID once per document from the first reporting provider.
3. **No overlay without a provider**: WHILE none is registered, active work MUST be empty without notice.
   devkit-docs itself reads no work status, branch or work-document layout.
4. **Provider failure isolation**: IF loading or calling fails or results are malformed, THEN devkit-docs MUST
   discard that provider's entire result, warn once with `DOCS_OVERLAY_FAILED` (`extension: <name>`) and apply
   other providers.
5. **Skipped sources reported**: For each provider reporting skips, devkit-docs MUST list sources and reasons in
   one `DOCS_ACTIVE_WORK_PARTIAL` notice without changing exit even under `--strict`.
6. **Active work is read-only**: Active work MUST NOT write files, fetch or create, move or delete Git refs.
   `resolve`, `refs`, `search` and rules MUST NOT compute it.
7. **List opt-in**: With `--active-work`, `list` MUST keep only otherwise selected documents with work before
   paging, adding work IDs to lines and items to JSON records. Otherwise `list` MUST NOT call active-work
   providers.

### 3.8 Area Rollup (`AreaRollupUseCase`)

In `devkit_docs.features.evidence.usecases.area`, `AreaRollupUseCase().execute(root, area, ...)` returns a rollup
(`to_dict()`, §4.3). `AreaListUseCase().execute(root, ...)` lists areas for unknown-area fixes. Both take
`namespace`, `all_namespaces` and `read_only` (read the parse memo without writing it). Rollup options `with_evidence`, `active_work`,
`blockers` and `with_remarks` default off.

1. **Area rollup**: Each `AreaRollupUseCase` call MUST compute from the index in `list` namespaces (`namespace`,
   `all_namespaces`, else current directory's selection, `CAP-DOCS-namespaces`) without writing files, fetching
   or creating, moving or deleting Git refs.
2. **Area membership**: The rollup MUST select all current indexed documents matching frontmatter `area` exactly
   except case, excluding substrings.
3. **Unknown area**: IF no indexed document in selected namespaces (history included) has that frontmatter
   `area`, THEN the rollup MUST raise `DOCS_AREA_UNKNOWN` (`AreaUnknownError`). The fix MUST list their areas as returned by
   `AreaListUseCase`.
4. **Capability rows**: Each area capability MUST show status and counts of rules, planned and partial rules
   (`CAP-DOCS-contract-evidence#computed-status`) and `entrypoints`. Area invariants follow with the same fields
   except `entrypoints`.
5. **Evidence opt-in**: With `with_evidence`, each row MUST include linked and unlinked counts from
   `CAP-DOCS-contract-evidence#evidence-report` sources. Disabled means no source runs and `null` counts. Failed
   collection warns `RULE_EVIDENCE_UNCOLLECTED` with `null` counts. Unavailable sources warn
   `EVIDENCE_SOURCE_UNAVAILABLE` as in `devkit docs show` (`CAP-DOCS-contract-evidence` §4).
6. **Related decisions**: The rollup MUST list accepted decisions referencing or tracing an area document or
   rule (`CAP-DOCS-document-model#outcome-traces`), excluding superseded decisions. For each decision, count
   traces into the area, including planned and stale subtotals (`CAP-DOCS-document-model#trace-state`).
7. **Related operations guides**: The rollup MUST list operations documents referencing area documents or listed
   in an area document’s `related_operations`.
8. **Area active work**: With `active_work`, the rollup MUST report work items per area document including
   capabilities (`CAP-DOCS-document-lookup#active-work-providers`,
   `CAP-DOCS-document-lookup#document-level-matching`). Otherwise `active_work` is `null` without provider calls.
9. **Area blockers**: With `blockers`, the rollup MUST list each matched blocker with its area documents
   (`CAP-DOCS-document-lookup#blocker-matching`) and count distinct matched blockers. Otherwise list and count
   are `null` without provider calls.
10. **Area notices never fail**: The rollup MUST return warnings and notices under `notices` without raising.
11. **Area remarks**: With `with_remarks`, the rollup MUST read area remarks in selected namespaces
    (`CAP-DOCS-volatile-remarks#remark-location`, `CAP-DOCS-volatile-remarks#remark-selection`), report kind,
    signals (`CAP-DOCS-volatile-remarks#remark-signals`) and renewals, summarize total and drifted counts and
    skip invalid remarks with `REMARK_INVALID`. Otherwise no remark reads and `null` counts.

Order capabilities, decisions and operations by ID, other area documents by kind (`CAP-DOCS-document-model`) then
ID. Use the first document's area spelling in the summary. No paging (`ADR-area-rollup`).

### 3.9 Blockers Overlay (the rollup's `blockers`)

1. **Blocker providers**: With rollup `blockers`, devkit-docs MUST call all `devkit.docs.blockers` entry points
   in name then value order as `provider(root, documents)`. Results give skipped sources with reasons and
   blockers with `id`, `kind` (`problem`, `question`, `dependency` or `feedback`), one-line `summary`, `source`
   reference and workspace-relative document `paths`.
2. **Blocker matching**: Blocker `paths` MUST match exact indexed workspace-relative document paths. Documents
   MAY carry multiple blockers sorted by ID. Keep each blocker ID once from the first reporting provider.
3. **No blockers without a provider**: WHILE none is registered, blockers MUST be empty without notice.
   devkit-docs itself reads no work status, envelope, feedback severity or branch for blockers.
4. **Blocker provider failure isolation**: IF loading or calling fails or results are malformed, THEN
   devkit-docs MUST discard that provider's entire result, warn once with `DOCS_OVERLAY_FAILED`
   (`extension: <name>`) and apply other providers.
5. **Skipped blocker sources reported**: For each blocker provider reporting skips, devkit-docs MUST list
   sources and reasons in one `DOCS_BLOCKERS_PARTIAL` notice (`NOTICE`).
6. **Blockers are read-only**: Blockers MUST NOT write files, fetch or create, move or delete Git refs. `show`,
   `list`, `resolve`, `refs`, `search` and rules MUST NOT compute them.

Collapse `summary` whitespace to single spaces. `id`, `summary` and `source` are nonempty text. Providers return
plain data:
`{"items": [{"id", "kind", "summary", "source", "paths": [<path>, ...]}], "skipped": [{"source", "reason"}]}`.

### 3.10 Document graph

1. **Graph discovery**: `docs graph schema` MUST show node labels, relationships, scalar properties, directions,
   selection, syntax, limits and a runnable parameterized example.
2. **Read-only query**: The graph MUST accept only one parsed read-only Cypher statement in the published
   subset, excluding mutations, procedures, extension loading and external file or network access.
3. **Bound parameters**: The engine MUST receive named parameter values separately from the statement.
4. **Execution budget**: IF execution exceeds 10 seconds or is interrupted, THEN the command MUST stop the reader
   and exit 2 without partial results.
5. **Bounded traversal**: Beyond the record limit (default 50, maximum 500) or 65,536 data bytes, paths, detail
   and query MUST mark complete-record sequences truncated.
6. **Optional engine**: Ordinary document commands, rules, schema, paths and detail MUST work without GraphQLite.
7. **Graph selection**: After repository-wide resolution the graph MUST omit endpoints and edges filtered by
   namespace or history (default current documents across all namespaces).
8. **Directed paths**: The graph MUST list distinct paths to selected depth (1–3) by length then directed hop
   keys, stopping branches after revisiting a document on that path.
9. **Rule seed**: For rule seeds the first hop MUST follow `CAP-DOCS-document-lookup#rule-refs`, later hops
   joining by document.
10. **Review summary**: Each hop MUST appear once in authored direction, counted by physical source, source
    rule, relation, target and unresolved reason, naming cited target rules and their errors.
11. **Citation detail**: Hop expansion MUST page all contributing occurrences in source order with written
    target, field, workspace-relative path, line, column and character span.
12. **Changed evidence**: For changed hop evidence detail MUST reject the handle, exit 2 and advise repeating
    traversal.
13. **Cypher rows**: Within result limits the graph MUST preserve requested columns, row multiplicity, nulls and
    explicit order, applying DISTINCT only on request.
14. **Cypher depth**: The parser MUST require positive ordered literal bounds for directed ranges and reject
    statements whose maximum total across all patterns exceeds 3 hops.
15. **Engine availability**: IF the optional engine cannot load, THEN query MUST exit 2 with an installation remedy.
16. **Oversized citation**: For an over-budget occurrence detail MUST mark omitted text, retain the source
    locator and count it as returned for paging.
17. **Query input**: The parser MUST refuse a statement or JSON parameter object over 8,192 UTF-8 bytes each.
18. **String fidelity**: Before engine truncation query MUST reject parameters and indexed graph properties
    containing embedded NUL.
19. **Oversized hop**: IF one path's hops exceed the full data budget, THEN paths MUST signal truncation and
    omit largest hops, retaining handle, count, relation, target and rule errors and proposal flag for detail.
20. **Change inputs**: Changes MUST compare HEAD to the working tree including eligible untracked documents or,
    with `--staged`, to the selected commit index.
21. **Snapshot isolation**: Each projection MUST read all documents, replacement statements and document
    settings from its own capture.
22. **Snapshot refusal**: During capture or revalidation, listing or read failures (`DOCS_GRAPH_SNAPSHOT`) and
    input changes (`DOCS_GRAPH_CHANGED`) MUST cause exit 2 without a report.
23. **Read isolation**: The command MUST leave files and Git state unchanged.
24. **Relationship changes**: Reports MUST list resolution losses first, other semantic changes next and
    location-only moves last.
25. **Repeated citations**: The report MUST count each distinct transition by physical source, source rule, fragment
    and both sides' relation, spelling, endpoint, resolution and supersession semantics.
26. **Snapshot citation detail**: Transition detail MUST page all contributing occurrences in source order with
    field and locator on each applicable side.
27. **Change evidence**: IF the evidence of a change group changes, THEN detail MUST reject the handle with exit 2.
28. **Change report budget**: Changes and detail MUST page within graph limits, retaining usable handles or
    source locators for oversized records.
29. **Comparison membership**: Each input MUST follow ordinary document walk eligibility, excluding hidden
    Markdown files.
30. **Change pairing**: For unchanged citations changing derived relation, reports MUST show both relations in
    one transition.
31. **Comparison namespace**: A selected namespace unknown on either side MUST raise `ARGUMENT_INVALID`.
32. **Committable index**: Any unmerged or intent-to-add entry in the selected index, even outside document
    roots, MUST fail staged comparison with exit 2 and `DOCS_GRAPH_SNAPSHOT` without a report.
33. **Interaction views**: Both matrices (element-by-action, step-by-element) and read-only Cypher interaction
    links MUST use the same selected occurrences.
34. **Interaction selection**: Both presentations MUST exclude interactions with source or resolved endpoint
    outside the view.
35. **Matrix direction**: For a UX element the matrix MUST select its authored rows for outgoing traversal
    or rows targeting it for incoming traversal.
36. **Matrix input**: A resolved non-UX matrix seed or explicit depth MUST cause exit 2 with `ARGUMENT_INVALID`.
37. **Route distinction**: Matrix cells MUST distinguish routes by physical source, item association, action,
    step bindings, state transition, destination and capability citations including fragments and rule errors.
38. **Route count**: Route counts per cell MUST include each contributing row once before paging.
39. **Matrix traceability**: Route detail MUST page all contributing occurrences in source order with exact
    cells and source locations.
40. **Matrix evidence change**: Changed route evidence MUST invalidate the handle in detail (exit 2,
    `ARGUMENT_INVALID`).
41. **Matrix budget**: Matrix and detail pages MUST respect graph limits with usable next offset and handle or
    source locator per oversized record.
42. **Engine independence**: Matrix listing and expansion MUST work without the optional Cypher engine.
43. **Path continuation**: Nonfinal ordinary path pages MUST report exact total and next offset.
44. **Page progress**: WHEN the offset is below the total, a page of ordinary paths MUST contain at least one path.
45. **Hidden history**: At depth 1, if the view hides historical documents one hop from the seed in the
    selected direction, ordinary paths MUST report their count and text output MUST print the command including them.
46. **Filtered seed**: For a filtered seed the command MUST exit 2 with `ARGUMENT_INVALID` naming each excluding
    filter and a command without it.
47. **Rule-seeded evidence**: For rule seeds first-hop counts and detail MUST cover only rule-selected
    citations.
48. **Single evidence command**: Given a path, matrix or change report handle, detail MUST page contributing
    occurrences without listing options.

Loss means a resolved document, rule or entry stops resolving. Resolving a missing or ambiguous document without
its cited rule or entry still counts as change. Break ties by source ID, path, earlier relation (later for
additions), then compact JSON bytes of `[source_rule, fragment, before, after]` with present sides as arrays in
§4.3 field order. Filtered endpoints exclude occurrences. Unresolved targets alone do not fail comparison.
Changes need no query engine. See `DESIGN-document-graph-refresh` for capture, pairing and handles.

Directed hop keys order source ID, path, source rule, relation, target ID or written name, target path and
unresolved reason. A hop handle joins `h-` and 16 hex characters of SHA-256 over that key, any incoming rule
seed's rule and occurrences ordered by character span then occurrence ID (physical source path, starting offset,
ordinal within document). Matrix handles start `m-`, change handles `c-`. Hop and route handles exclude view
because it selects all or no citations per document pair or rows per route.

Detail rebuilds Markdown evidence and compares full handles. Changed citation text, position or resolution
expires handles, including changes to target path, rule error, supersession scope or matrix step/item text or
line. Unrelated document edits and commits preserve validity. Unique aliases select physical owners even for
duplicate canonical IDs.
Limits outside 1–500 raise `ARGUMENT_INVALID`. Graph reads may reuse the index memo read-only. No database or
handle registry persists across calls.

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
   Matching exact-text memo reads remain eligible. The non-writing scope covers the whole resolve call,
   including Material IDs alongside a Knowledge address. Resolving Materials alone uses the ordinary
   workspace memo policy of `CAP-DOCS-document-model#memo-writes`.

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

1. **Batch validation**: IF structure or any source-independent argument check fails, THEN reject the batch
   before reading documents. The command MUST exit 2 with `ARGUMENT_INVALID`.
   Test: `packages/devkit-docs/tests/unit/features/documents/test_batch.py`.
2. **Ordered answers**: After successful workspace load a valid batch MUST return one outcome per input position
   in order from 1, including duplicates, empty pages and lookup failures.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
3. **Independent choices**: On unchanged sources batches MUST preserve each standalone page’s ordered passages,
   requested text, statuses, scopes, bases, match reasons, consumers, purposes and visible notices.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
4. **Independent traversals**: On unchanged sources ordinary path batches MUST preserve standalone direction,
   visibility, order, handles and page budgets including oversized-hop fallback.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
5. **Batch diagnostics**: For each shared condition after visibility and selection, emit one advisory. It MUST
   name exactly the affected positions in order.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
6. **Batch continuation**: Each nonfinal page MUST give a request-only continuation with original selection and
   next offset.
   Test: `packages/devkit-docs/tests/integration/features/documents/test_graph.py`.
7. **Fresh batch**: Each invocation MUST use current evidence under standalone freshness rules.
   Test: `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`.
8. **Batch exit**: Batches with results MUST return the highest individual exit code under invocation
   strictness.
   Test: `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`.

Conditions comprise source, reason, severity, code and remedy. Under §3.1, choices suppress hidden scan failures
and warn on missing owners. Graph paths keep ordinary repository-wide index warnings. Resolution, visibility and
unknown namespace errors stay request-local. Shared load failures return only the ordinary command error
envelope.

## 4. Interfaces & Data Contracts

### 4.1 Usage

See the [command reference](../../../reference/development/reference/docs.md#usage).
Use `devkit docs resolve ID...` for paths and rule or entry lines, `refs ID [--direction in|out] [--supersedes]`
for citations or replaced scope and `list [KIND]...` for filtered browsing (§3.4).
`devkit docs graph` offers `schema`, `paths ID [--direction in|out] [--depth N]`, `detail HANDLE`, `changes` and
bounded Cypher `query` (§§3.10, 4.3).

```bash
devkit docs choices --owner CAP-DLV-adaptive-development --namespace global
devkit docs refs ADR-example --supersedes
devkit docs resolve CAP-CORE-search UC-find-docs
devkit docs refs 'CAP-CORE-search#ranking' --direction in
```

`devkit docs choices --batch JSON` and `devkit docs graph paths --batch JSON` replace selection, seed and paging
flags with a nonempty request-object array. Excludes matrices. See
[fields, limits and retries](../../../reference/development/reference/docs.md#batch-independent-lookups).

Without paths, standalone `choices` requires `--owner`, `--subject`, `--area` or explicit namespace selection
as in `list`. Add one `--mode KEY` to explain. Repeatable `--path FILE` requires a mode and allows only an
optional feature owner as seed. `--text` includes exact passages. See §3.5 for `--offset` and `--limit`.

`devkit docs knowledge` and `devkit docs terms [SPELLING] [--topic TOPIC]` accept
`--namespace NAME` or `--all-namespaces` and §3.5 paging. Text prints one `[TOPIC]`
or `[TERM]` row per item. JSON includes `topics` or `terms`, `total`, `offset`, `limit`,
`namespace` and `notices`. Each row includes `namespace` (omitted in text without
registered namespaces) and `topic`. Topic rows add `pages` and `entries`.
Term rows add `address`, `name`, `meaning`, `path` and `line` (ID declaration or entry heading).

### 4.2 Text Output

Each batch block, failures included, starts with `[REQUEST: position=1]` for its input position. Success retains
ordinary rows, page-local numbering and continuations. Stderr identifies positions (`requests=1,3`).

- `resolve` emits `[DOCUMENT: <id> kind= status= path=]`,
  `[CAP_RULE: <document ID>#<slug> document=<document ID> document_status= path= line= name=]` for either
  rule-bearing kind or `[KNOWLEDGE_ENTRY: <id> document= path= line= name=]`. Append `alias=<alias>` for document
  aliases including in compound IDs.
- `refs` emits `[REF: <id> path= status= fields= count=]` (§3.3).
- `list` emits
  `[DOCUMENT: <id> kind= status= path= [overlay fields] active_work= tasks= task_kind= planning_effort= dev_effort= severity= scope= target= namespace= title=]`.
  Show `tasks=` only for specs. See §3.4 for proposal, feedback, namespace and active-work conditions and §3.6
  for overlay fields such as `planning_branch=`.
- Use `-` for empty, `yes`/`no` for booleans and JSON strings for values containing whitespace, quotes,
  brackets, `=` or backslash. Paging follows §3.5.

```text
[REF: UC-find-docs path=docs/behavior/usecases/core/UC-find-docs.md status=active fields=body,usecases count=2]
[REF: UC-removed path=- status=- fields=body count=1]
[DOCUMENT: SPEC-search kind=spec status=draft path=specs/2026-10/20261002-search/spec.md tasks=1/2 title="Search"]
```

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

Success and notices exit `0`, warnings `0` (`1` under `--strict`). Argument errors, unavailable graph engines,
failed graph queries, unverifiable comparisons and unresolved or duplicate document, rule or entry IDs outside
`choices` exit `2`. Unresolvable valid `choices` owner keys warn.

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `DOCS_CHOICES_INCOMPLETE` | `WARNING` | `devkit_docs.base.errors.ChoicesIncompleteWarning` | `choices` cannot verify source, owner, passage, adoption, scope, basis, path declaration or purpose link. Restore access or repair missing, conflicting, ambiguous or cyclic links. |
| `DOCS_GRAPH_SNAPSHOT` | `ERROR` | `AdvisoryError` | Capture or revalidation failed. Repair access, resolve conflicts and stage or remove intent-to-add entries before retry. |
| `DOCS_GRAPH_CHANGED` | `ERROR` | `AdvisoryError` | Inputs changed during comparison. Retry once they are stable. |
| `CONFIG_INVALID` | `ERROR` | `ConfigError` | A captured project configuration is malformed TOML. Repair the indicated snapshot. |
| `DOCS_GRAPH_ENGINE` | `ERROR` | `AdvisoryError` | Engine load or query failed. |
| `DOCS_GRAPH_TIMEOUT` | `ERROR` | `AdvisoryError` | Query timed out or was interrupted. |
| `DOCS_ID_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedIdError` | No document declares the ID. |
| `DOCS_ID_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateIdError` | Multiple documents declare this ID. `[TARGET]` lists them. |
| `DOCS_ENTRY_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `UnresolvedEntryError` | Missing or malformed key in the resolved document. |
| `DOCS_ENTRY_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `DuplicateEntryError` | Repeated key in resolved glossary. |
| `DOCS_RULE_UNRESOLVED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.UnresolvedRuleError` | `resolve`, `refs`, `graph paths` encounter an invalid slug or missing rule in a resolved capability. |
| `DOCS_RULE_DUPLICATE` | `ERROR` (`MAINTENANCE`) | `devkit_docs.base.errors.DuplicateRuleError` | `resolve`, `refs`, `graph paths` encounter repeated slugs within a document. `[TARGET]` lists lines. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `DocumentInvalidWarning` | Outside `choices`, warn on uninspectable directories or entries under `docs/` or `specs/`. Warn and omit unreadable files and malformed frontmatter. Missing optional roots are silent. `refs` retains warnings before `DOCS_ID_UNRESOLVED` (JSON `notices` in `{"error": ...}`). Keep parseable workspaces indexed and visible for repair despite conflicting records, unregistered namespaces or identity collisions. |
| `DOCS_AREA_UNKNOWN` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.AreaUnknownError` | No indexed frontmatter `area` match across selected namespaces including history. `AreaRollupUseCase` suggests their areas (`CAP-DOCS-document-lookup#unknown-area`). |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | Invalid batch structure, repeated batch flag or outer selector with batch. Tokenless spelling or invalid topic or list kind for topic. Invalid or competing choice seeds, mode, path or selector combination, or no seed, path or explicit namespace selection for choices. Invalid graph request or stale handle. Rule or non-decision ID for `refs --supersedes`. Negative `--limit` or `--offset`. `--where` missing `=`, field or value. Unknown `--namespace` or combined with `--all-namespaces` in `list` (also area `namespace` and `all_namespaces`). |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | Malformed `[tool.docs]` including namespaces in `list` or graph data commands (`CAP-DOCS-namespaces`). |
| `DOCS_ENTRYPOINTS_PATH_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.EntrypointsPathError` | `list --file` violates `CAP-TRACE-code-entrypoints` path contract. |
| `DOCS_OVERLAY_FAILED` | `WARNING` | `devkit_docs.base.errors.OverlayFailedWarning` | Load, call or result failure for `list` (`devkit.docs.status_overlay`, including invalid or reserved fields, §3.6), `list --active-work`, `show` or rollup `active_work` (`devkit.docs.active_work`, `CAP-DOCS-document-lookup#provider-failure-isolation`), or rollup `blockers` (`devkit.docs.blockers`, `CAP-DOCS-document-lookup#blocker-provider-failure-isolation`). Omit its result and identify `extension: <name>` in detail. CLI exits per §4.4. Rollup returns `notices`. |
| `DOCS_ACTIVE_WORK_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.ActiveWorkPartialNotice` | Skipped provider sources in `list --active-work`, `show` or rollup `active_work` (`CAP-DOCS-document-lookup#skipped-sources-reported`). `[DETAIL]` lists `<source>: <reason>`. Exit unchanged even under `--strict`. |
| `DOCS_BLOCKERS_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.BlockersPartialNotice` | Skipped provider sources in rollup `blockers` (`CAP-DOCS-document-lookup#skipped-blocker-sources-reported`). `[DETAIL]` lists `<source>: <reason>` under `notices`. |
| `REMARK_INVALID` | `WARNING` | `devkit_docs.features.remarks.models.errors.RemarkInvalidWarning` | Rollup `with_remarks` skips invalid area remarks and reports under `notices` (`CAP-DOCS-volatile-remarks#remark-reads`). |
| `DOCS_LIST_STATUS_UNKNOWN` | `NOTICE` | `devkit_docs.base.errors.ListStatusUnknownNotice` | `list --status` value absent from shown statuses (§3.6) across selected kinds (default all), history and namespaces. `[FIX]` lists observed statuses. Filter and exit unchanged. |
| `DOCS_LIST_AREA_NO_MATCH` | `NOTICE` | `devkit_docs.base.errors.ListAreaNoMatchNotice` | `list --area` substring absent after other filters, including history (`CAP-DOCS-document-lookup#area-without-a-match`). `[FIX]` lists remaining areas. Filter and exit unchanged. |
