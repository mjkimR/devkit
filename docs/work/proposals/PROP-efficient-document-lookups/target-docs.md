---
id: PROP-efficient-document-lookups-target
title: Document lookup batching and evidence display
status: draft
proposal: PROP-efficient-document-lookups
created_at: 2026-12-29
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/reference/development/reference/docs.md
---

# [Blueprint] Document lookup batching and evidence display

## 1. Capability changes

Add the following rules to `CAP-DOCS-document-lookup`. Retain ordinary single-query flags,
text and JSON, including the meaning of repeated `--path` within one choice.

1. **Batch validation**: IF any request fails structural or pre-read argument checks, THEN the CLI MUST
   reject the whole batch before document lookup with `ARGUMENT_INVALID` and exit 2.
2. **Ordered answers**: WHEN the batch passes validation, the CLI MUST return one numbered outcome per
   input in order, including duplicates, empty pages and lookup failures.
3. **Independent choices**: WHEN a choice batch runs on unchanged inputs, the reader MUST preserve
   each standalone selection's ordered rows, exact requested text, statuses, scopes, reasons,
   consumers, purposes, notices and pagination.
4. **Independent traversals**: WHEN a paths batch runs on unchanged inputs, the reader MUST preserve
   each standalone traversal's direction, ordering, handles, history visibility and page limits.
5. **Batch diagnostics**: WHEN several requests report the same condition, the CLI MUST emit
   one advisory identifying all and only the affected request positions.
6. **Batch continuation**: WHEN a page has more results, the CLI MUST provide a continuation
   for that request alone with its original selection and next offset.
7. **Fresh batch**: WHEN a later invocation starts, the reader MUST derive answers from current
   inputs under the standalone freshness rules.
8. **Batch exit**: WHEN the batch finishes, the command MUST use the highest exit code of its
   individual requests under the invocation's strictness setting.

### Interface additions

Add `--batch JSON` to `docs choices` and ordinary `docs graph paths`. Supply the flag once with
a nonempty JSON array of objects. Array position starts at one. Each object represents one
request to that command. Only workspace, format and common output flags apply outside the
array. Reject an outer seed, selection or page flag even when its explicit value equals the
default. Reject unknown keys, duplicate keys, nonfinite numbers, nulls, wrong types and
invalid combinations. Do not coerce booleans to integers. Name the offending position and
field when identifiable. Preserve normal CLI usage errors for unparseable outer flags.

| Command | Object fields |
| --- | --- |
| Both | Optional `namespace` string and integer `offset` and `limit` with the command's ordinary bounds and defaults. |
| `choices` | Optional strings `owner`, `subject`, `area`, `mode`, nonempty string array `paths` if supplied, booleans `all_namespaces` and `text`. Apply the standalone seed, namespace and mode checks to each object, including a path-only request with mode. |
| `graph paths` | Required string `seed`, optional `direction` (`in` or `out`, default `out`), integer `depth` (1–3, default 1) and boolean `history`. No `matrix`. Use the ordinary default view across namespaces. |

Validate every request's source-independent arguments before opening documents.
Known syntax does not prove that an owner exists or that a namespace is configured.
Treat resolution and visibility failures as item outcomes, including an unknown namespace
where the single query refuses it. A missing choice owner remains a warning.
An unreadable common workspace or failed shared load that prevents every lookup is a command
failure under the existing boundary. Do not turn unexpected exceptions into item warnings.

For text emit `[REQUEST: position=1]` before each outcome on stdout. The block ends at the next
header or end of output. Keep normal rows, including per-page match numbering and complete
basis and route fields. Keep ordinary page, history and next-command lines. A failed lookup
with no data still has a header. Each advisory on stderr names all affected positions
in its message, for example `requests=1,3`. Keep the original code, action, targets and remedy.
Emit warnings, then notices, then errors in first occurrence order within each class. Keep headers with rows when filtering.
For stable attribution after independent filtering, select the object by position in JSON.

For JSON emit one object with `results`, `errors` and `notices` arrays. Each result has
`position`, `exit_code` and `data` (the standalone success payload without `notices`, or
`null` for an error). Each collected advisory is the normal dictionary with an added
`positions` array of distinct one-based positions in ascending order, even for a single request.
Emit it once under `errors` or `notices` in collection order. No advisory goes to stderr.
For a command failure before results use the standard `error` envelope.
`--strict` raises warning-only success to 1 and never lowers an error exit of 2.
Notices alone leave success at 0. Keep the normal quiet, verbose and closed-reader behavior.

Apply visibility and selection before grouping advisories. Group by the same underlying cause,
source, severity, code and remedy across requests. Different sources or reasons with the same
code stay distinct. Keep each affected item's strict exit even if an earlier item reported
the condition. For example, two identical missing-owner queries around a complete choice yield
one warning for positions 1 and 3, strict exits 1, 0, 1 and process exit 1.
A hidden namespace contributes no warning to a request that could not see the affected source.
See `CAP-ADV-agent-advisory-protocol` §8 and `CAP-DOCS-document-lookup#warnings-and-notices`.

For a choice JSON continuation advance `offset` by the returned item count if below `total`.
For paths use `next`. In text the next command uses ordinary flags for the affected request.
Retain the 50 default, 500 maximum and 65,536-byte data budget **per traversal**,
including the oversized-hop fallback and its detail handle. Limits apply independently.
A batch can return more bytes than one page. Choose the group and page sizes accordingly.
Keep `choices` limit 20 by default, 0 for all. An empty page is explicit.

## 2. Use cases

Extend `UC-find-the-right-documents` steps 1g and 3c.

- A planner compares the same owner under two modes and an area. One selection has incomplete
  evidence. The planner sees which request needs repair and can trace each mode to its own source.
- A Scout follows incoming and outgoing links. A missing seed between valid seeds leaves
  both answers usable. The Scout requests the next page of one and opens a handle from the other.
  If the evidence changes, the Scout repeats only the affected traversal.

## 3. Architecture and decisions

The documents feature already owns these commands in `ARCH-05-2-components`.
Keep the same feature edges and process lifetime. `ARCH-08-1-agent-output`,
`CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol` already cover the channels,
paging, collected errors, strictness and advisory shape. No architecture rule or accepted
decision changes. No cross-command executor or persistent data format is needed.
`INV-request-ownership` governs published backlog state. A lookup changes none of it.

For Development, reuse the validation and execution in
`packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py#ChoicesUseCase`
and `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py#GraphPathsUseCase`.
Factor pre-read validation once for both forms. Share only the invocation's source capture
and matching namespace configuration. Keep selection state, notices and graph projection
local to each request. Use the existing choices snapshot and the graph's read-only index
with captured text to avoid mixing a later file read into an earlier index.
A later call reads anew. No atomic filesystem snapshot during concurrent edits is promised.
After an edit verify the affected evidence again under `ADR-direct-scout-discovery` §4.

Use `packages/devkit-dist/src/devkit_dist/features/project/models/strict_json.py#strict_json_loads`
with constant rejection through the existing project dependency. Keep the CLI's
`packages/devkit-dist/src/devkit_dist/adapters/cli.py#fields_line`, `echo_page` and
`echo_json` rendering paths. Reuse the existing graph paging renderer for hidden history.

## 4. CLI reference and checks

Add the syntax above to `docs/reference/development/reference/docs.md` with both examples.

```sh
uv run devkit docs choices --batch '[{"owner":"CAP-DOCS-document-lookup","mode":"sdd"},{"owner":"CAP-DOCS-document-lookup","mode":"adaptive"},{"area":"documents","limit":1}]'
uv run devkit docs choices --area documents --limit 1 --offset 1
uv run devkit docs graph paths --batch '[{"seed":"CAP-DOCS-document-model#kinds","direction":"in"},{"seed":"CAP-DOCS-document-model#kinds","direction":"out"}]' --format json
```

If the second seed is misspelled, correct that seed and rerun only
`uv run devkit docs graph paths CAP-DOCS-document-model#kinds --direction out`.
Keep `graph detail` separate. Explain that the caller chooses and checks evidence.
Add a mixed-outcome example to the code table using the existing diagnostic codes.

Test object validation before loading and ordinary flags without a batch in unit tests.
In integration tests compare each item against a separate call, including changed inputs,
aliases, duplicates, mixed namespaces, history and path combinations. Exercise one repeated cause across two selections, a hidden scan problem
and distinct causes sharing a code. Compare the advisories mapped back to each affected position. In CLI tests check both channels, JSON, strict exits, partial
success, continuation, stale handles and each retained data budget. Run the paired delivery
check in `MAT-lookup-replay`.

## 5. Before and after

One process per selector or directed seed becomes one process per independent group.
The caller still controls what to inspect next. Every choice keeps its evidence inline.

## 6. Responsibility impact

| Responsibility | Source and maintenance decision | Verification |
| --- | --- | --- |
| Domain | Position correlates a response only. The physical passage in `DESIGN-choice-identity` and the directed hop in `CAP-DOCS-document-lookup` retain their meaning. No new domain identity. | Repeat one request and compare identity and ordering. |
| Design | The documents use cases share one local read. No identity derivation, graph comparison or persisted representation changes in `DESIGN-choice-identity` or `DESIGN-document-graph-refresh`. Keep this local mechanism in source. | Change source between invocations and recheck the affected item and handle. |
| Operations | The existing CLI remedy remains the action owner. The capability owns attribution and the reference explains retry. No service, durable state or new recovery owner. | Follow the indicated retry, including a filter omission and a strict partial choice. |
