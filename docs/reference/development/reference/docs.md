# devkit_docs

Commands, configuration, codes and extension points of the `devkit-docs` distribution: the document model, the
`devkit docs` command group, the `devkit-contract` pytest plugin and the `docs` bundle. `CAP-DOCS-document-model` owns
the model, `CAP-DOCS-document-lookup` the lookup commands, `CAP-DOCS-contract-evidence` the evidence and
`CAP-DOCS-volatile-remarks` the remarks and `CAP-DOCS-invariant-models` the models; this page lists their surface.

## Usage

```bash
uv run devkit docs --version                       # [VERSION: devkit-docs <version>]
uv run devkit docs resolve CAP-DOCS-document-model # workspace-relative path; a rule ID also prints its line
uv run devkit docs refs ADR-document-system --direction in
uv run devkit docs list capability --active-work
uv run devkit docs search "contract evidence" --query "linked tests" --query "rule coverage" --limit 5 --explain
uv run devkit docs evidence CAP-DOCS-contract-evidence --status unlinked
uv run devkit docs show CAP-DOCS-contract-evidence
uv run devkit docs remarks list
uv run devkit docs model check INV-request-ownership   # needs Java and the pinned checker
```

Every command takes `-w/--workspace-root` (default: the devkit project containing the current directory),
`--format text|json` and the shared output options `-q`, `-v` and `--strict`.

| Command | Effect |
| --- | --- |
| `devkit docs resolve <ID>...` | Path of each document ID; a rule ID `<document ID>#<slug>` also prints its line |
| `devkit docs refs <ID>` | Documents the ID references (`--direction out`) or that reference it (`--direction in`); takes a rule ID `<document ID>#<slug>`; `--supersedes` lists a decision's supersession pairs with their replaced scope |
| `devkit docs graph` | Discover the schema, trace paths, expand evidence, compare Git snapshots and run bounded read-only Cypher |
| `devkit docs list [KIND]...` | Current documents, filtered by `--status`, `--topic`, `--area`, `--where`, `--file`, `--namespace`; `--history` adds historical ones; `--active-work` keeps the documents an active proposal or spec targets and adds their work IDs |
| `devkit docs knowledge` | Count pages and glossary entries per namespace and topic |
| `devkit docs terms [SPELLING] [--topic TOPIC]` | List each matching sense and its meaning, address and source line |
| `devkit docs search <QUERY>... [--query TEXT]... [--explain]` | One ranked list for the positional query and optional rewrites. Hybrid mode boosts focused passages in the first 60 candidates per query before combining ranks. Explanation shows ranks and exact matches by input number (`CAP-DOCS-document-search`). The `search` extra (devkit's embedding runtime) enables the dense and hybrid `--mode` |
| `devkit docs evidence [ID]...` | Per rule, the collected tests marked `@pytest.mark.contract("<document ID>#<slug>")`, merged with the tests of the declared evidence sources its selection routes to, and the computed status (`linked`, `unlinked`, `planned` or `partial`; `--status` selects by it), counted per area |
| `devkit docs show <ID>...` | One rule's status, cited decisions, entrypoints, tests and text, a selected knowledge page or entry with evidence, or a Living Spec document's metadata, with the active work of each document and the invariant documents a capability follows |
| `devkit docs model check <INV ID>` | Run every configuration of the document's TLA+ model, or those `--only` names, compare each result and write `record.json` after a complete passing run; `--workers` sets the parallel processes |
| `devkit docs remarks add\|list\|renew` | Write and read one Markdown file per transient fact under a docs root's `remarks/<area>/`, outside the document index, with non-blocking signals |

The area rollup has no command: the library use cases `AreaRollupUseCase` and `AreaListUseCase`
(`features/evidence/usecases/area.py`), which the repository viewer calls, roll up one capability area (its
capabilities and invariant documents with rule-status counts, its other documents, the accepted decisions whose references or Decision
Outcome traces name them and the related operations guides) with the opt-in options `with_evidence`, `active_work`,
`blockers` and `with_remarks`.

## Compare documentation starters

Run `uv run devkit docs skeleton` in the project or pass `-w <root>`. It compares local files with the
installed package offline. Add `--format json` for `full`, `files`, `created`, `guidance` and `notices`.
Only `--diff` includes project text. Its unified diff shows the local file on the left and the installed
starter on the right. Review it locally and merge useful changes by hand.

| File status | Meaning and action |
| --- | --- |
| `current` | The bytes match the installed starter. |
| `update` | The project still has the original. Review the newer starter. |
| `customized` | Only the project changed. Keep its wording. |
| `both_changed` | Both sides differ from the original. Adapt useful additions to the project. |
| `unknown` | The files differ and no original hash is available. Preserve local work. |
| `new` | The full preset offers an absent file without a prior record. Preview sync. |
| `missing` | A required path is absent. Follow the repair guidance below. |
| `created` | This run created the missing guide. |
| `blocked` | Inspect the path and its parents for links or inaccessible entries. |

For `docs:core`, `uv run devkit docs skeleton --fix` creates only missing starter READMEs in areas
with Markdown content. For the full preset, run `uv run devkit sync --dry-run` and then `uv run devkit sync`.
Both routes record original hashes in `.devkit/docs-skeleton.json`. Track it with the guides.
A matching receipt hash fills a gap when available. Plain full sync preserves those known hashes
for future checkouts. Existing files without either record keep an unknown origin. Repeating repair preserves edits. Neither route creates Steering guidance.

## Find and maintain Knowledge

Keep lookup and reuse read-only. To request curation, name the finding or invoke `/kit-knowledge`
with the optional Essential skills preset. Only workflows that explicitly enable automatic curation
can start it without a request. See `CAP-DOCS-docs-bundle#knowledge-cue`.

Use the same evidence standard for internal and external findings. For example, keep a team's
raw benchmark in Materials. Explain the verified result in Knowledge with the exact workload,
revision and limits. Check a published result against its own conditions before combining them.

```bash
uv run devkit docs search "character feet shift after trimming transparent sprite margins" \
  --query "how to keep animation frames aligned when cropping sprites" \
  --kind knowledge --limit 5 --explain
uv run devkit docs terms pivot
uv run devkit docs show 'KN-animation-glossary#pivot'
uv run devkit docs resolve 'KN-animation-glossary#pivot' MAT-trim-trial --format json
uv run devkit docs refs 'KN-animation-glossary#pivot' --direction in
uv run devkit docs knowledge
uv run devkit docs list knowledge --topic animation
uv run devkit docs terms pivot --topic animation
```

Use the project or registered package docs root. Copy `.devkit/managed/docs/templates/knowledge.md`
for a page or `.devkit/managed/docs/templates/knowledge-glossary.md` for a topic's short definitions.
Save under `reference/knowledge/<topic>/` as `KN-<slug>.md` or `glossary.md`. Choose a lowercase,
hyphen-separated topic other than `materials`. The list filter takes knowledge alone.
To trace a citation, resolve the exact Knowledge address with the Material IDs from the evidence row.
This keeps the entire call read-only even on error. Check the actual row and cited passage at the stated
revision. Resolving both paths alone cannot establish a citation. A standalone Material lookup can create
or refresh the ordinary transient parse memo (`CAP-DOCS-document-model#memo-writes`).

Use `knowledge` for `[TOPIC]` counts and `terms` for `[TERM]` rows, or request JSON `topics`
and `terms`. Both follow list namespace selection and accept `--limit` (20 by default,
0 for all) and `--offset`. A spelling matches a complete token sequence, including a translation.
If several meanings appear, select a topic. A valid empty result exits 0. A spelling with no
tokens or an invalid topic gives `ARGUMENT_INVALID`. Repair missing entry keys or definitions
at the reported `DOCS_DOCUMENT_INVALID` locations before retrying.

Only `search --kind knowledge` ranks pages and individual entries. Default and mixed searches
rank whole files. A topic requires Knowledge alone. Follow the hit's `address` with `docs show`.
The `id` identifies the parent file. Check `section`, `line` and `reason` to see where a
match came from. A dense result points to metadata for the whole sense. With `--explain`,
`[ADDITION]` lines or JSON query `additions` show each added term and its origin.
Project spellings take priority. A spelling shared across senses adds no Knowledge alternatives
until you narrow the selection. Before broad file searches, start with a neutral English rewrite.
Use `--query` for a distinct English formulation of the same question, even for English input.
Only when permitted and useful for an exact match, add the relevant original fragment with another
`--query`, for example a registered local term or error message.
For known addresses, go directly to the source.
Use the declared choice route below for governing decisions.

Fill in English `id`, `type`, `title`, `summary`, `when` and optional `terms`, `related` and `aliases`.
Keep translated spellings on body `Equivalent:` lines. Use an explicit entry key as in `## Pivot {#pivot}`.
Give the entry an English `Definition:`, one or more `When:` lines and any alternate `Terms:`.
For a page choose concept, method, pattern, standard or case. Give each claim evidence.

```text
Evidence: `MAT-trim-trial` | Frame offsets | build 42 | 2026-12-28 | Unrotated sprites only
Evidence: https://example.org/manual | Placement | 2 | 2026-12-28 | Unrotated sprites only
```

A code-span material ID can replace the URL. Review the passage and limits yourself.
Resolve returns `KNOWLEDGE_ENTRY` with `id`, `document`, `path`, `line`, `name` and any `alias`
in text and JSON. Show returns `KNOWLEDGE` and selected Markdown, including topic, type and parent
active work in its output. Omit the key to open the whole glossary.

Before promoting a sense, check incoming citations. Transfer the explanation, equivalents and evidence,
repair current citations including quick references, then remove the old entry. Retire an empty glossary
after repairing its document links. Check the staged change with `uv run devkit rules check --staged`.
The companion rule reports selected deletions with remaining citation locations.
Keep project adoption decisions with their owners. See `CAP-DOCS-documentation-ownership#knowledge-senses`.

## Find applicable choices

```sh
uv run devkit docs choices --owner CAP-DLV-adaptive-development --namespace global
uv run devkit docs choices --subject delegation --namespace mobile --text --format json
uv run devkit docs choices --area delivery --all-namespaces
uv run devkit docs choices --namespace mobile
```

Without files, pass one seed (`--owner`, `--subject` or `--area`) or select a namespace explicitly.
An owner can be a canonical ID, alias or scoped direction record. Namespace selection and
`--offset` and `--limit` follow `list`. Use `--limit 0` for every row. See
`CAP-DOCS-document-lookup#choice-selection` for selection and authority limits.

Add one `--mode KEY` to explain a selection. Use a lowercase scope slug other than `all`.
To include files, use one or more `--path FILE` with that mode. Supply either no seed or one
feature `--owner` (capability or use case). For example, from the workspace root run

```sh
uv run devkit docs choices --mode adaptive --path src/cart.py --path tests/test_cart.py --text
```

Use canonical workspace-relative file names. Do not include an absolute path, drive prefix,
backslash, control character, empty segment, `.` or `..` segment, `?`, bracket or star.
Files need not exist. The Intent header's nonempty `paths` list follows the same grammar
with stars allowed. Use `*` within a segment or a whole `**` segment. Other characters are
literal. See `DESIGN-choice-identity` for a complete example. Request a hidden package
with `--namespace NAME` or span packages with `--all-namespaces`.

Declare the source in one paragraph of consecutive lines outside code. Leave a blank line between
declarations. A stable record key is the file stem. Moving its area keeps that key.
For an Intent record, start from `.devkit/managed/docs/templates/intent.md`, which holds the declaration, and read
`intent-writing`. A direct original can use plain text such as
`Basis: The project owner chose complete exports over faster delivery for every final export.`
A summary of an ADR decision cites the governing clause. In either case verify the original and its scope.
Use `Choice: #fragment | exact clause` to narrow a heading or rule to one unique literal clause.
For a heading spanning different statuses, select one clause at a time. A clause inside a rule
requires a valid, unique rule ID and carries that rule's status.

```text
Subject: delegation
Owning area: delivery
Scope: adaptive
Choice: #host-discretion
Basis: `ADR-adaptive-host-discretion` leaves orchestration to the Host.
```

- Give a subject one owning area per root, or `none` for area-free applicability.
  A scope is a lowercase slug or `all`. Repeat `Choice` for passages with the same basis.
- At a consumer, use `Applies: global/delegation` for a subject or
  `Applies: global/intent/delegation#coordinator` for a specific passage. Declare the applicable
  scope or place the adoption under its named heading. A citation alone adopts nothing.
  For a project choice in a package area, check which feature adopts the exact linked passage.
  For `DOCS_CHOICES_INCOMPLETE`, check the reported declaration even when its `Subject` is
  missing. Follow its `Applies` and `Refines` links. Check the reported files for duplicate
  IDs and aliases. A package can adopt its own choices and project choices. Repair the
  scope or target and retry.
- In capability frontmatter, `invariants: [INV-example]` adopts each listed
  target in every declared mode. Without a declaration it applies in mode `all`. An invariant document that
  declares no choice is followed for its rules alone.
  `DESIGN-choice-identity` explains how overlapping locators identify one passage.
- To explain a package refinement, link to the exact adopted choice with `Refines: CAP-ID#rule`
  and state the remaining discretion in `Within`. Each feature that adopts the refinement also
  needs the project passage in the same mode. Another feature's link cannot supply it.
- For a consequence use `Basis: derived`,
  one or more `Premise: CAP-ID#rule | exact premise` lines and a `Reasoning` line.
  Check the basis of each premise in turn. Quote the exact text, including its spacing.
  Whitespace between supported clauses needs no separate proof. A failed premise leaves its
  conclusion out of the result.
- JSON returns `items`, `consumers`, `total`, `limit`, `offset` and `notices`.
  Each item carries `subject`, `source_scope`, `applicable_scope`, `owner`, `path`,
  `start_line`, `end_line`, `basis`, `status` and `source_link`.
  `source_scope` names the source root, for example `global`. `applicable_scope` pairs the root
  and mode, for example `mobile/explicit`. A direction record uses `root/steering/key` or
  `root/intent/key` as its owner key. A passage adds the fragment, as in
  `global/steering/delegation#value`. The source link appends `#L<start>-L<end>` to the path.
  Each consumer carries `subject`, `source_scope`, `applicable_scope` and the feature ID in `owner`.
  Paging limits passages and leaves the consumer list complete.
  Add `--text` for the exact passage. Text mode prints `CHOICE`, `CONSUMER` and `PAGE` records.
  Invalid arguments exit 2. Incomplete results exit 0, or 1 under `--strict`.
- With `--mode`, each item adds `reasons`. Each reason has `kind` (selector, adoption,
  refinement or path), source `path`, one-based `line` or zero-based `index`, `route`,
  `basis` and `status`. A reason through a planned source has status `planned` even for an active passage.
  A path reason adds `pattern` and `file`. A route joins source locations
  with ` -> `, for example `shop/intent/cart@docs/packages/shop/direction/intents/sales/cart.md#L6`.
  Text prints a `MATCH` per reason with the one-based `row` on the page.
- The explained page also adds `purposes` (`PURPOSE` in text). Each link names `child`,
  `parent`, the declaring `path` and `line`, the parent's `parent_path` and its `status`.
  Follow a parent with a separate owner query. For a cycle, check every reported line and
  remove the unsupported links. Rerun after repairing the declaration.

## Batch independent lookups

Use `--batch JSON` once on `docs choices` or ordinary `docs graph paths` when the next
request does not depend on the previous answer. Supply a nonempty array of objects for one
command. Input order fixes the one-based positions. Keep only workspace, format and output flags (`-w`, `--format`, `--strict`,
`-q` and `-v`) outside the array. Even an explicit default such as `--offset 0` belongs inside.

| Request | Fields and defaults |
| --- | --- |
| Either | Optional string `namespace`, integer `offset` (0 or greater, default 0) and integer `limit`. |
| Choices | Optional strings `owner`, `subject`, `area`, `mode`, nonempty array of strings `paths`, booleans `all_namespaces` and `text` (default false). The limit defaults to 20 and 0 selects all. |
| Graph paths | Required string `seed`, optional `direction` (`in` or `out`, default `out`), integer `depth` (1–3, default 1) and boolean `history` (default false). The limit defaults to 50 and ranges from 1 to 500. |

Use ordinary choice combinations, including a mode with paths alone or with a feature owner.
A namespace and `all_namespaces: true` conflict. Graph paths search across namespaces by default.
Keep `--matrix` and `graph detail` separate. Each traversal has its own 65,536-byte data budget.
An entire batch can exceed that size. Choose a group size that fits the reading budget.

```sh
uv run devkit docs choices --batch '[{"owner":"CAP-DOCS-document-lookup","mode":"sdd"},{"owner":"CAP-DOCS-document-lookup","mode":"adaptive"},{"area":"documents","limit":1}]'
uv run devkit docs choices --area documents --limit 1 --offset 1
uv run devkit docs graph paths --batch '[{"seed":"CAP-DOCS-document-lookup#kinds","direction":"in"},{"seed":"CAP-DOCS-document-lookup#kinds","direction":"out"}]' --format json
```

A malformed array, unknown or duplicate key, null, nonfinite number, wrong type or invalid
argument combination rejects the whole batch before lookup. The error identifies the position
and field when available. Booleans cannot stand in for integers.
A shared failure uses the ordinary `error` envelope. After validation, keep the successful answers
even if another request fails to resolve. For a misspelling in the second seed, correct it and run
`uv run devkit docs graph paths CAP-DOCS-document-lookup#kinds --direction out`.

- In text keep each `[REQUEST: position=1]` header with its block when filtering.
  A failed request still has a header. Stderr advisories identify affected positions
  with `requests=1,3`. Use the block's `[NEXT_CMD]` or `[HISTORY_CMD]` on its own.
- In JSON select by `results[].position`. Each result gives `exit_code` and the ordinary
  success payload without notices in `data`, or `null` there on failure.
  The top-level `errors` and `notices` arrays give each advisory once with its `positions`.
  For choices, add the number of returned items to `offset` and continue if below `total`.
  For paths, use `next` until null. Retain that request's filters.
- The highest item exit wins. With two identical missing owners around one complete
  selection, `--strict` gives 1, 0, 1 and one warning for positions 1 and 3.
  A lookup error still exits 2. Each invocation reads current sources.
  Choose which evidence to follow and check the decisive clauses and exceptions.

## Follow a citation

To see which documents cite one, run `docs refs`. Use `docs graph paths` for further hops, citation counts,
the cited rules and a handle that opens each citation in Markdown.

```bash
uv run devkit docs refs CAP-DOCS-document-model --direction in
uv run devkit docs graph paths CAP-DOCS-document-model#outcome-traces --direction in --depth 2
uv run devkit docs graph detail "$handle"
```

- `paths ID` accepts a document ID, alias or rule ID. Direction defaults to `out` and depth to 1
  (maximum 3). Hops retain the direction of the citation. A rule seed constrains the first hop.
  Later hops join by document. A document that cites the lookup capability need not cite its individual rules.
- One hop holds every citation from one source passage owner to one target document. JSON lists the cited rules in
  `fragments` with a count and any error each. An entry without `fragment` cites the whole document. Text lists the
  resolved rules in `rules`, with `-` for the whole document, and prints a `[RULE_ERROR]` line for each failed rule.
  With a `reason` the target itself is unresolved, and `rules` holds the rules as written.
- `total` counts every path. Follow `[NEXT_CMD]`, or pass JSON `next` as the next `--offset`, until it is null. A page
  holds each hop that its paths use, so an earlier hop can appear again.
- `detail HANDLE` opens a hop, a matrix route or a change without any other view option. It expires when
  its citations change in text or position or resolve differently, for example after a cited rule is renamed. Edits to
  unrelated documents keep it valid. Lines and columns start at 1. Slice the Markdown at the zero-based character offsets
  `[start, end)` to recover omitted text.
- `paths`, `changes` and `query` default to current documents across every namespace. `--history` adds
  historical documents. `--namespace NAME` selects the named package plus global documents.
  At depth 1 `hidden` counts the historical documents that `[HISTORY_CMD]` adds. If the view omits the seed, the error
  names the filter and gives a command that shows it. For parity with `refs`, include history and omit the namespace filter.
- `--limit N` accepts 1–500 records, default 50. Results also have a 65,536-byte data budget, so a page can end before
  its limit. A successful response exits 0, including when `truncated` is true.

Text prints the facts that all records of a page share once in `[SHARED]`. `[PATH]` rows appear above depth 1 and use
the local numbers on `[HOP]` rows. A repeated endpoint path appears only once unless its ID has multiple paths on the page.
JSON paths always contain full handles. Detail emits `[OCCURRENCE]`. Query emits `[COLUMNS]` and `[ROW]`. Every result
includes `[SUMMARY]` in text and `notices` in JSON.
For invalid requests (`ARGUMENT_INVALID`, error), check the bounds and syntax or renew a stale handle with the command
in the fix. Seed errors use the same ID and rule errors as `refs`. Index warnings and configuration errors follow
`CAP-DOCS-document-lookup` §4.5.

If the hops of one path exceed the budget, `truncated` is true and the largest are reduced. A reduced hop has
`omitted: true`, `handle`, `count`, `relation`, `proposed` and any `reason` and `rule_errors`. It omits endpoint IDs, paths
and rule fragments. Open `detail` with its handle. An oversized occurrence there carries `omitted: true`
and the locator fields `path`, `field`, `line`, `column`, `start` and `end`. Recover the original text from
that span even when the page has no continuation.

### Trace an action to its source

Which actions open a supporting file? Compare the incoming routes by action, then by use case step.

```bash
uv run devkit docs graph paths UX-read-supporting-artifact --direction in --matrix element-action
uv run devkit docs graph paths UX-read-supporting-artifact --direction in --matrix step-element
uv run devkit docs graph detail "$handle"
```

The two sources share “Open supporting file” and `UC-read-formal-document` step 5. Read `[SHARED]`
once. Copy a `[ROUTE]` handle into `handle` to compare the feedback at the source line.
For more routes follow `[NEXT_CMD]`. After an edit to a listed row or to a step or item it names, rerun the listing to replace
its stale handle. To inspect one element's own actions, omit `--direction in`. Both matrices select
direct interactions, so omit `--depth`.

An absent item means the trigger has no selector. To associate a specific item, end its Content
bullet with ` {#item:files}` and its Trigger cell with ` {item:files}` in the same document.
Keep the key unique there. Neither matrix requires the query engine.

With the graph extra, compare `row_id` to `occurrence` in detail. The optional match retains actions
that serve no resolved step.

```bash
uv run devkit docs graph query \
  'MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id})
   OPTIONAL MATCH (i)-[:SERVES]->(s:Step)
   RETURN i.source AS element, i.occurrence AS row_id, i.trigger AS action,
          s.key AS step_key, i.feedback AS feedback ORDER BY element, row_id' \
  --params '{"id":"UX-read-supporting-artifact"}'
```

### Review citation changes

From the Git root, compare HEAD with working documents, including eligible untracked files.
Use `--staged` to compare with the commit index instead. An unborn branch has an empty starting graph.

```bash
uv run devkit docs graph changes
uv run devkit docs graph changes --staged --format json
uv run devkit docs graph detail "$handle"
```

Suppose `ADR-bare-planned-markers` cites `CAP-DOCS-document-model` three times in its body.
Stage deletion of the capability in a fixture and restore just the working copy. The staged comparison
shows one loss with `count=3` for those citations. The working comparison shows none. Open the staged
group's `handle` to inspect the three locations on both sides.

- Every run compares two complete projections, writes no file and needs no saved state.
- The handle names its side, history and namespace, so `detail` takes none of them. It stays valid after edits to
  unrelated documents. A named namespace must exist in both snapshots. Omit the namespace to compare registry edits.
- Read `before_id` and `after_id` as snapshot digests. JSON `groups` pair `before` and `after` sides,
  with null for the absent side of an addition or removal. `kind` is `lost`, `changed`, `added`, `removed` or
  `moved`. `detail` returns `occurrences` with both sides. For exact fields see `CAP-DOCS-document-lookup` §4.
- Follow `next` with `--offset` until null. Both lists use the graph limits above. For `omitted` rows,
  open the group handle or recover the passage from the locator in the corresponding snapshot.

### Ask a Cypher question

Only `query` needs `devkit-docs[graph]` and Python with extension-enabled SQLite 3.45 or newer.
Pass one statement and its JSON object separately. The following query lists source documents up to
two reference hops from the graph decision.

```bash
uv run devkit docs graph query \
  'MATCH (:Document {id: $id})<-[:REFERENCES*1..2]-(d:Document) RETURN DISTINCT d.id AS source ORDER BY source LIMIT 50' \
  --params '{"id":"ADR-document-graph-comparisons"}' --format json
```

Before writing a statement, run `uv run devkit docs graph schema` for the node labels, relationships, properties, syntax,
limits and runnable examples. Use named scalar parameters without embedded NUL for values
and alias projected properties with `AS`. The combined maximum depth across fixed and variable-length
matches is 3. The statement and the parameter object each support up to 8,192 UTF-8 bytes.
JSON `columns` follows projection order and `rows` retains repeated matches unless you ask for `DISTINCT`.
A stale handle or refused input exits 2. Repeat `paths` for fresh evidence or check `schema` for the
accepted grammar. Engine errors and the 10-second execution deadline also exit 2 without partial rows.
For a widely cited document, reduce the upper bound, choose a narrower seed or use `graph paths`.
A small LIMIT may still require many intermediate matches.

## Contract marker plugin

Every pytest run of an environment that installs devkit-docs loads the `devkit-contract` plugin (`pytest11` entry
point, `adapters/pytest_plugin.py`), consumer projects included, with no configuration. It registers the `contract`
marker, `--contract-index`, `--contract-strict` and the ini option `contract_strict`, and loads the project and its
documents only when a collected test carries the marker, so unmarked suites run unchanged.

A marker argument that is not a rule ID of the project's capabilities is a `ContractMarkerWarning`: its link is
dropped and the test still runs. `--contract-strict` or `contract_strict = true` turns it back into a collection
error, as does a project's `filterwarnings = error`. A test carrying the project's own `contract` marker therefore
warns: add `-p no:devkit-contract` to the project's pytest `addopts` and keep `contract` in its own `markers`. Managed
rule tests that `devkit rules test` runs name devkit's own rule IDs, so in a consumer project they warn as unresolved
and need no action. After upgrading, run `uv sync` before testing.

## Configuration

`uv run devkit config template` writes the supported keys of `.devkit/config.toml` as commented defaults.

| Key | Type | Default | Effect |
| --- | --- | --- | --- |
| `[[tool.docs.namespaces]]` `name`, `path` | string, string | none | A package with its own Living Spec under `docs/packages/<name>/`, its sources at `path` (`CAP-DOCS-namespaces`) |
| `[[tool.docs.evidence.sources]]` `name`, `command` | string, argument list | none | A suite pytest does not collect (a frontend runner, for example) that counts as rule evidence |
| `[[tool.docs.evidence.sources]]` `cwd`, `setup`, `capabilities` | optional | none | Working directory, the setup named as the fix when unavailable, and the capabilities whose selection runs the source |
| `[tool.docs.models]` `path`, `version`, `sha256` | strings, all required | none | The TLA+ checker file for the models of invariant documents: workspace-relative or starting with `~/`, its version and the SHA-256 of its content (`CAP-DOCS-invariant-models`) |

An evidence source's command writes the `--contract-index` JSON format to `DEVKIT_CONTRACT_INDEX`; devkit validates
and canonicalizes its rule IDs and merges its tests after the pytest collection. A source with `capabilities` runs only
when the selection holds one of them, and a key it writes for another capability never counts. A source that exits
`69` or whose bare command is not on `PATH` is unavailable: the rules of its scope without a counted test and not
`planned` or `partial` have no status (`uncollected`). Any other failure degrades `devkit docs show` to the lookup
without statuses (`CAP-DOCS-contract-evidence` section 3.7).

## Codes

| Code | Level | Condition | Fix |
| --- | --- | --- | --- |
| `ARGUMENT_INVALID` | error | A command-level `error` rejects an outer selector, repeated batch flag, invalid object or source-independent argument before lookup | Correct the input and resubmit the array. |
| `ARGUMENT_INVALID` | error | A batch entry in `errors` names `positions` with an unknown namespace or a seed excluded by its filters | Keep the successful answers. Correct the namespace or filters and retry only the listed requests. |
| `DOCS_ID_UNRESOLVED` | error | In a paths batch with valid seeds around a missing ID, only position 2 fails | Keep positions 1 and 3. Correct the second seed and retry it separately. |
| `DOCS_SKELETON_UNAVAILABLE` | error | Inspection or creation failed, or the original hash file is malformed | Check permissions, regular files and the recorded SHA-256 values before retrying. |
| `DOCS_CHOICES_INCOMPLETE` | warning | A declaration, source, target, clause, scope, coverage pattern or purpose link is missing, ambiguous, cyclic or inconsistent | Check the reported source and links, resolve the conflict and repeat with `--strict` |
| `DOCS_ENTRY_UNRESOLVED` | error | Invalid or missing entry key | Show the parent glossary and use its exact key. |
| `DOCS_ENTRY_DUPLICATE` | error | Several headings declare this key | Inspect all listed lines, separate the keys and repair references. |
| `ARGUMENT_INVALID` | error | Invalid topic, incompatible kind or mixed knowledge and rule lookup | Choose a valid topic with knowledge alone. Run show separately for knowledge and rules. |
| `CONTRACT_MARKER_INVALID` | warning (`ContractMarkerWarning`); error under `--contract-strict` | A `contract` marker argument is not a rule ID of the project's documents; a failed resolution names its `DOCS_ID_*` or `DOCS_RULE_*` code instead | Correct the marker to an existing `<document ID>#<slug>` |
| `EVIDENCE_MARKER_INVALID` | warning | `devkit docs evidence`: a marker or a source key is not a rule ID, does not resolve or lies outside the scope; it is dropped | Correct the marker or the source's written key |
| `EVIDENCE_SOURCE_UNAVAILABLE` | warning; exit `1` only under `--strict` | An evidence source exits `69` or its bare command is not on `PATH`; the report continues | Run the source's `setup` |
| `EVIDENCE_SOURCE_FAILED` | error, exit `2` | An evidence source fails in any other way | Fix the source command |
| `MODEL_RESULT_UNEXPECTED` | error, exit `1` | `devkit docs model check`: a configuration gave another result than the manifest expects, an error or none in its time limit | Correct the rule, the model or the entry and run again |
| `MODEL_INPUT_CHANGED` | error, exit `1` | An input of the run changed while it ran | Finish the edit and run again |
| `MODEL_CHECKER_UNAVAILABLE` | error, exit `2` | Java does not start, or the checker file is missing or has another SHA-256 | Install Java 11 or newer and put the pinned file at its path |
| `MODEL_CHECKER_UNDECLARED` | error, exit `2` | `[tool.docs.models]` is missing or malformed; `RULE-invariant-model` reports it when a document has a model | Declare `path`, `version` and `sha256` |
| `MODEL_MANIFEST_INVALID` | error, exit `2` | `model.toml` is missing, malformed or does not fit the rules or files; `RULE-invariant-model` reports it too | Correct the entry the message names |
| `DOCS_GRAPH_SNAPSHOT` | error | A Git or document input could not be captured, including unmerged or intent-to-add entries anywhere in the selected index | Restore access, resolve conflicts, then stage the intended content or remove the intent-to-add entry before retrying |
| `DOCS_GRAPH_CHANGED` | error | An input changed during comparison | Let edits and Git operations finish and retry the comparison |
| `DOCS_GRAPH_ENGINE` | error | The optional engine could not load or execute the read | Install `devkit-docs[graph]`, check SQLite, remove any embedded NUL and compare the statement with `docs graph schema` |
| `DOCS_GRAPH_TIMEOUT` | error | The reader exceeded the execution budget or was interrupted | Reduce the number of hops or narrow the selected view |
| `DOCS_ADR_TRACE_PLANNED_STALE` | hygiene note | `devkit rules check -p hygiene` (extension `docs-adr-traces`): a Decision Outcome item of an accepted decision has a `(planned)` or drafted-rule trace naming what has landed | Update the trace (`CAP-DOCS-document-model`) |
| `REMARK_SIGNAL` | hygiene note | `devkit rules check -p hygiene` (extension `docs-remarks`): a signal of a remark | Renew, update or remove the remark |
| `REMARK_INVALID` | hygiene warning | A remark file is invalid | Correct or remove the remark file |

`DOCS_` codes of the model live in `base/`.

## Extension points

devkit-docs knows no delivery process. Other distributions register through entry points:

| Entry point group | Provider registers | Read by |
| --- | --- | --- |
| `devkit.docs.status_overlay` | How `devkit docs list` shows proposals under Planning (devkit-development) | `devkit docs list` |
| `devkit.docs.active_work` | Which proposals and specs are under way per document (devkit-development) | `devkit docs show` (rule and Living Spec document IDs), `devkit docs list --active-work`, the area rollup's `active_work` option |
| `devkit.docs.blockers` | What holds a document up: pending questions, unresolved problems and unfinished dependencies of the work targeting it, blocking feedback on it (devkit-development) | the area rollup's `blockers` option only |

devkit-docs itself provides the `devkit.context_documents` provider (`features/documents/services/context_documents.py`):
`devkit get-context` lists a registered namespace's mirror of a `docs/`-rooted context directory
(`docs/packages/<name>/reference/background/`) when the working directory lies in that package, and names the other namespaces'
under `documents_elsewhere`. It also provides the `devkit.hygiene` extensions `docs-adr-traces`
(`features/governance/usecases/adr_traces.py`) and `docs-remarks` (`features/remarks/usecases/hygiene.py`).

## Document placement

- A milestone lives at one docs root, global `docs/` or a registered namespace's `docs/packages/<name>/`:
  planned/active in its `work/roadmap/`, done/dropped in its `_archive/work/roadmap/`. IDs and aliases resolve in both
  locations. History visibility remains status-derived. Document rules report invalid placement without moving files
  or changing lifecycle status.
- A milestone's optional `proposals` list accepts exact proposal anchor IDs. Each proposal belongs to
  at most one milestone across all namespaces. An empty or omitted list declares no members.
  Use `depends_on` for milestone prerequisites. `RULE-document-reference` rejects concrete milestone
  IDs in other documents, including frontmatter, plain text, links and code. Use `MS-<slug>` for syntax.
- The formal role kinds `design` (DESIGN), `domain` (DOMAIN) and `operations` (OPS) append to the public `Kind`
  values: a `system/designs/<AREA>/DESIGN-<slug>/design.md` bundle, `system/domain/<AREA>/DOMAIN-<slug>.md` or flat
  `reference/operations/OPS-<slug>.md` with `id`, `title`, `status` and a double-quoted English `summary` (plus `area` matching
  the area directory for a design or domain document), then `# [ID] title`. Status is the shared Living Spec status
  (`planned`, `active`, `retired`); history browsing exposes retired documents while `resolve` and `refs` still work.
- A retired document lives under its docs root's archive, `<docs-root>/_archive/<kind-directory>/<remainder>`; the
  author moves it with `git mv`, and the rules judge it by its logical path, the same path without `_archive/`.
- Optional typed `related_designs`, `related_domains` and `related_operations` lists work on every indexed kind.
  Same-prefix aliases retain identity; no reciprocal role links are required. Existing Document/Reference JSON keys
  stay unchanged.
- Independent Markdown detail has its own formal ID (a peer bundle for a design); ID-free parent-owned support belongs
  in the design bundle, or under `<PARENT-ID>/artifacts/` beside a domain or operations document, and supporting
  Markdown names its parent. Rename, area and root moves carry support and repair ordinary links. Only DESIGN accepts
  optional safe existing workspace-relative `entrypoints` for source reading and reverse `--file` lookup; DOMAIN and
  OPS use body links instead.

If old files remain in a project or package, move them manually to the grouped locations in
`CAP-DOCS-document-model#purpose-groups`. Compare occupied destinations before moving anything.
The skeleton and document writers refuse affected writes until the old files are gone.

## Bundle and subagents

The auto-selected `docs` bundle ships the shared writing instructions, the formal and reference page templates, the
`doc-writer` role file and the document rules (`document-reference`, `knowledge-reference-change`, `capability-rule-ids`,
`decision-supersession`, `id-convention`, `invariant-model`, `spec-format`, `traceability-link`, `document-summary`,
`steering-documents`, `ux-links`, `ux-coverage`, `code-entrypoints`); `CAP-DOCS-docs-bundle` lists them. Run
`uv run devkit get-context docs` before document work.

devkit-docs requires devkit-essential with an exact pin, so every installation also receives the auto-selected
`essential` bundle: its default `subagents` preset deploys the generic subagents `role-worker`, `scout`, `reviewer`,
`implementer` and `moonshot-designer` with the orchestration stance (`.devkit/managed/essential/orchestration.md`)
and its five optional reads in `.devkit/managed/essential/orchestration/`. The shared design instructions
at `.devkit/managed/essential/moonshot.md` work independently of the optional `kit-moonshot` skill. `devkit sync`
with `docs:core` deploys `.devkit/managed/docs/roles/doc-writer.md` for the `essential` bundle's `implementer`: pass
its absolute path in the `implementer` prompt to delegate a document draft. Role files narrow boundaries and set return
fields; they never widen the host tool block or fixed limits. Role keys and overrides name the `essential` bundle:

```toml
[subagents]
roles = { "essential:scout" = { level = "compact" }, "essential:reviewer" = { level = "standard" } }
```

`uv run devkit override create essential:<subagent>` writes `.devkit/overrides/essential/subagents/<subagent>.md`;
`uv run devkit override create docs:roles` writes `.devkit/overrides/docs/roles/doc-writer.md`. Projection rules and
model-level mappings: `CAP-DIST-agent-projections` and the [distribution reference](distribution.md).

Installing devkit-development mounts both command groups. Select assets with `uv run devkit add development`. `uv run devkit remove development` removes selected assets,
not installed Python command extensions. A clean document-only runtime installs devkit-docs without devkit-development.

## Modules

Paths are relative to `packages/devkit-docs/src/devkit_docs/`.

- `features/documents/`: the document model (`models/`), the index and its memo (`repositories/`), namespaces,
  references and dependencies (`services/`), the active-work and blockers overlays (`services/active_work.py`,
  `services/blockers.py`), the Decision Outcome trace parser and trace state (`models/traces.py`,
  `services/traces.py`), browsing, graph queries and search (`behavior/usecases/`) and the commands (`cli/`).
- `features/governance/`: the document rules' implementations, the services they share and the stale-trace hygiene
  extension (`behavior/usecases/adr_traces.py`).
- `features/evidence/`: contract marker validation, the collected evidence index and its evidence sources
  (`behavior/usecases/collect.py`, `services/sources.py`, `repositories/sources.py`), the computed rule status
  (`services/status.py`), `devkit docs evidence`, `devkit docs show` and the area rollup use cases
  (`behavior/usecases/area.py`); `adapters/pytest_plugin.py` is its pytest transport.
- `features/remarks/`: volatile remarks and their hygiene extension (`behavior/usecases/hygiene.py`); the area rollup's
  `with_remarks` option adds the area's remark layer.
- `base/`: the `DOCS_` errors and the document layout vocabulary.
