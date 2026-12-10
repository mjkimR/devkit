# devkit-docs

The devkit document system for AI coding agents, built on [devkit](../../README.md). One Python package ships:

- the document model: kinds, IDs, frontmatter, references, aliases, namespaces and the document index;
- the `devkit docs` command group (`devkit.commands`): `resolve`, `refs`, `list`, `search`, `evidence`, `show` and `remarks`;
  `resolve` and `refs` also take a capability rule ID `<CAP ID>#<slug>`, `refs <ID> --supersedes` lists a decision's
  supersession pairs with their replaced scope, `evidence` reports per rule the collected
  tests marked `@pytest.mark.contract("<CAP ID>#<slug>")`, merged with the tests of the declared evidence sources
  its selection routes to, and the rule's computed status (`linked`, `unlinked`, `planned` or `partial`; `--status`
  selects by it), counted per area, and `show <ID>` prints one rule's status, cited decisions, entrypoints, tests
  and text, or a Living Spec document's metadata, with the active work of each document and rule capability
  (`CAP-DOCS-contract-evidence`);
  `area <AREA>` rolls up one capability area: its capabilities with rule-status counts, its other documents, the
  accepted decisions whose references or Decision Outcome traces name them and the related operations guides, with
  opt-in evidence counts (`--with-evidence`) and active work (`--active-work`) (`CAP-DOCS-document-lookup`);
- the pytest plugin `devkit-contract` (`pytest11` entry point, `adapters/pytest_plugin.py`), which validates
  `contract` markers at collection and warns about invalid ones;
- the auto-selected `docs` bundle and its document rules (`document-reference`, `capability-rule-ids`,
  `decision-supersession`, `id-convention`, `spec-format`, `traceability-link`, `document-summary`,
  `steering-documents`, `ux-links`, `ux-coverage`, `code-entrypoints`);
- the `[tool.docs]` settings (document namespaces and evidence sources) and their config template;
- the `devkit.context_documents` provider (`features/documents/services/context_documents.py`): `devkit get-context`
  lists a registered namespace's mirror of a `docs/`-rooted context directory (`docs/packages/<name>/steering/`)
  when the working directory lies in that package, and names the other namespaces' under `documents_elsewhere`;
- the `devkit.hygiene` extension `docs-adr-traces` (`features/governance/usecases/adr_traces.py`): a whole-workspace
  `devkit rules check -p hygiene` notes each Decision Outcome item of an accepted decision whose `(planned)` or
  drafted-rule trace names what has landed (`DOCS_ADR_TRACE_PLANNED_STALE`, `CAP-DOCS-document-model`);
- volatile remarks (`features/remarks/`, `CAP-DOCS-volatile-remarks`): `devkit docs remarks add|list|renew` write and
  read one Markdown file per transient fact under a docs root's `remarks/<area>/`, outside the document index, with
  non-blocking signals; the area rollup's `with_remarks` option adds the area's remark layer, and the `devkit.hygiene`
  extension `docs-remarks` (`features/remarks/usecases/hygiene.py`) notes each signal of every remark
  (`REMARK_SIGNAL`) and warns about each invalid remark file (`REMARK_INVALID`).

It knows no delivery process. devkit-spec builds on it and adds proposals, spec bundles, workflows and the
lifecycle rules; it registers how `devkit docs list` shows proposals under Planning through the
`devkit.docs.status_overlay` entry point, and which proposals and specs are under way per document through the
`devkit.docs.active_work` entry point, which `devkit docs show` (on rule and Living Spec document IDs),
`devkit docs list --active-work` and the area rollup's `active_work` option read, and what holds a document up
(pending questions, unresolved problems and unfinished dependencies of the work targeting it, blocking feedback on
it) through the `devkit.docs.blockers` entry point, which only the area rollup's `blockers` option reads. Contracts
start at `CAP-DOCS-document-model`; repository documentation starts at [docs/README.md](../../docs/README.md).

## Use in a project

devkit-spec depends on devkit-docs, so installing devkit-spec installs it. To use it on its own:

```bash
uv add --dev "devkit-docs @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-docs"
uv run devkit sync            # deploy docs:core without SDD lifecycle assets
uv run devkit add docs:docs-skeleton  # optional absent document scaffolds
uv run devkit docs --version   # [VERSION: devkit-docs <version>]
uv run devkit docs list        # the current Living Spec documents
```

The `search` extra enables dense and hybrid `devkit docs search` (devkit's embedding runtime).

### Contract marker plugin

Every pytest run of an environment that installs devkit-docs loads the `devkit-contract` plugin, consumer projects
included, with no configuration. It registers the `contract` marker, `--contract-index`, `--contract-strict` and the
ini option `contract_strict`, and loads the project and its documents only when a collected test carries the marker,
so unmarked suites run unchanged. A marker argument that is not a rule ID of the project's capabilities is a
`ContractMarkerWarning` naming `CONTRACT_MARKER_INVALID` or the `DOCS_ID_*`/`DOCS_RULE_*` code of the failed
resolution; its link is dropped and the test still runs, and `devkit docs evidence` reports it as
`EVIDENCE_MARKER_INVALID`. `--contract-strict` or `contract_strict = true` turns it back into a collection error, as
does a project's `filterwarnings = error`. A test carrying the project's own `contract` marker therefore warns: add
`-p no:devkit-contract` to the project's pytest `addopts` and keep `contract` in its own `markers`. Managed rule tests
that `devkit rules test` runs name devkit's own rule IDs, so in a consumer project they warn as unresolved and need
no action. After upgrading, run `uv sync` before testing.

### Evidence sources

A suite pytest does not collect (a frontend runner, for example) counts as rule evidence when the project declares
it in `[[tool.docs.evidence.sources]]` of `.devkit/config.toml` with a `name`, a `command` argument list, and
optionally `cwd`, `setup` and `capabilities`. The command writes the `--contract-index` JSON format to
`DEVKIT_CONTRACT_INDEX`; devkit validates and canonicalizes its rule IDs and merges its tests after the pytest
collection. A source with `capabilities` runs only when the selection holds one of them, and a key it writes for
another capability never counts. A source that exits `69` or whose bare command is not on `PATH` is unavailable: the
report continues with `EVIDENCE_SOURCE_UNAVAILABLE` (exit `1` only under `--strict`, the source's `setup` as the fix)
and the rules of its scope without a counted test and not `planned` or `partial` have no status (`uncollected`).
A key that is not a rule ID, does not resolve or lies outside the scope is dropped with `EVIDENCE_MARKER_INVALID`.
Any other failure is `EVIDENCE_SOURCE_FAILED` (exit `2`) and degrades `devkit docs show` to the lookup without
statuses (`CAP-DOCS-contract-evidence` section 3.7).

### Generic subagents and orchestration

Running `uv run devkit sync` with `docs:core` deploys five subagents, the model-invocable `orchestration` skill
(`context_prerequisite = false`), and the `doc-writer` role file (`.devkit/managed/docs/roles/doc-writer.md`) for
every selected agent (`claude-code`, `codex`, `antigravity`).

| Subagent | Purpose | Default level | Host notes |
| --- | --- | --- | --- |
| `scout` | Read-only research with internal (`path:line`) or web citations | `compact` | `claude-code` `native` (read-only queries via `Bash` and web tools), `codex` `emulated` (`read-only`), `antigravity` `native` |
| `reviewer` | Read-only critique and verification against stated criteria | `inherit` | `claude-code` `native` (`Write`/`Edit` disallowed, `Bash` enabled), `codex` `emulated` (inherits parent sandbox), `antigravity` `native` |
| `implementer` | Bounded edits within assigned paths without re-delegation | `inherit` | `claude-code` `emulated`, `codex` `emulated` (`workspace-write`), `antigravity` `unverified` |
| `role-worker` | General delegated work with web access and independent re-delegation | `inherit` | `claude-code` `native` (restricted tool list without MCP tools), `codex` `emulated` (`workspace-write`), `antigravity` `unverified` |
| `moonshot` | Brief-only alternative designer isolated from repository rules | `inherit` | `claude-code` `native` (`omitClaudeMd: true`, web tools only), `codex` `emulated` (brief-only isolation), `antigravity` `unsupported` (not projected) |

To narrow target agents or adjust subagent model levels in `.devkit/config.toml`, set `agents` and `[subagents]`
(valid levels: `inherit`, `minimal`, `compact`, `lean`, `standard`, `deep`, `maximal`; `[subagents.levels]` sets
partial per-host mappings), then re-run `uv run devkit sync`:

```toml
agents = ["claude-code", "codex"]

[subagents]
default_level = "inherit"
roles = { "docs:scout" = { level = "compact" }, "docs:reviewer" = { level = "standard" } }
```

To customize host settings or base prompts, run `uv run devkit override create docs:<subagent>` (writes
`.devkit/overrides/docs/subagents/<subagent>.md`); to customize `doc-writer`, run
`uv run devkit override create docs:roles` (writes `.devkit/overrides/docs/roles/doc-writer.md`).

- **Role-file specialization**: pass the absolute path of a role file (such as `.devkit/managed/docs/roles/doc-writer.md`
  on `implementer`, or a project-owned role file) in the prompt; a role file and payload can narrow boundaries and set
  return fields, never widen the host tool block or fixed limits.
- **Caller boundary checks**: on `emulated` or `unverified` hosts (and whenever `Bash` is enabled on `scout` or
  `reviewer`), verify write boundaries with a before/after worktree diff check.
- **`moonshot` briefs**: pass only the goal, success outcomes, hard invariants and settled constraints; omit repository
  paths, rules and conventions so the alternatives stay unanchored.

See `CAP-DIST-agent-projections`, `CAP-DOCS-docs-bundle`, and
[distribution.md](../../docs/development/reference/distribution.md) for full projection rules and built-in model-level
mappings.

## Modules

- `features/documents/`: the document model (`models/`), the index and its memo (`repositories/`), namespaces,
  references and dependencies (`services/`), the active-work and blockers overlays (`services/active_work.py`, `services/blockers.py`), the Decision Outcome
  trace parser and trace state (`models/traces.py`, `services/traces.py`), browsing and search
  (`usecases/`) and the commands (`cli/`).
- `features/governance/`: the document rules' implementations, the services they share and the stale-trace
  hygiene extension (`usecases/adr_traces.py`).
- `features/evidence/`: contract marker validation, the collected evidence index and its evidence sources
  (`usecases/collect.py`, `services/sources.py`, `repositories/sources.py`), the
  computed rule status (`services/status.py`),
  `devkit docs evidence`, `devkit docs show` (rules and Living Spec documents, with their active work) and the
  area rollup library use cases `AreaRollupUseCase` and `AreaListUseCase` with the `with_evidence`, `active_work`,
  `blockers` and `with_remarks` options (`usecases/area.py`; no command, the repository viewer calls them);
  `adapters/pytest_plugin.py` is its pytest transport.
- `base/`: the `DOCS_` errors and the document layout vocabulary.

The docs context owns shared writing instructions, steering discovery and templates. Run
`uv run devkit get-context docs` before document work. Installing devkit-spec additionally selects its lifecycle
assets. `uv run devkit remove spec` removes selected assets, not installed Python command extensions.
A clean document-only runtime installs devkit-docs without devkit-spec.

A milestone lives at one docs root, global `docs/` or a registered namespace's `docs/packages/<name>/`: planned/active in its `roadmap/` and done/dropped in its `_archive/roadmap/`.
A done or dropped milestone still at the legacy `roadmap/_archive/` stays indexed and is reported as misplaced.
The same IDs and aliases resolve in every location; history visibility remains status-derived.
Document rules report invalid placement without moving files or changing lifecycle status.

## Formal role documents

Kind.DESIGN (`design`, DESIGN), Kind.DOMAIN (`domain`, DOMAIN) and Kind.OPERATIONS (`operations`, OPS) append to
existing public Kind values. In global or registered package docs roots, write a designs/AREA/DESIGN-slug/design.md
bundle, domain/AREA/DOMAIN-slug.md or flat operations/OPS-slug.md with id, title, status and a double-quoted English
summary (plus `area` matching the area directory for a design or domain document), then
`# [ID] title`. Status is the Living Spec status every Living Spec kind shares: planned, active or retired; history browsing exposes retired documents while resolve/refs still work. A retired
document lives under its docs root's archive, `<docs-root>/_archive/<kind-directory>/<remainder>`; the author moves it
with `git mv`, and the rules judge it by its logical path, the same path without `_archive/`.
Optional typed related_designs, related_domains and related_operations lists work on every indexed kind. Same-prefix
aliases retain identity; no reciprocal role links are required. Existing Document/Reference JSON keys stay unchanged.

Use the shipped design/domain/operations templates and writing instructions. Independent Markdown detail has its
own formal ID (a peer bundle for a design); ID-free parent-owned support belongs in the design bundle, or under
PARENT-ID/artifacts/ beside a domain or operations document, and supporting Markdown names its parent. Rename, area
and root moves carry support and repair ordinary links. Only DESIGN accepts optional safe existing
workspace-relative entrypoints for source reading and reverse --file lookup; DOMAIN/OPS use body links instead.
The docs core bundle ships the shared writing instructions, the formal and reference page templates, the generic
development subagents, the model-invocable `orchestration` skill and the `doc-writer` role file; `CAP-DOCS-docs-bundle`
lists them.
