# devkit-docs

The devkit document system for AI coding agents, built on [devkit](../../README.md). One Python package ships:

- the document model: kinds, IDs, frontmatter, references, aliases, namespaces and the document index;
- the `devkit docs` command group (`devkit.commands`): `resolve`, `refs`, `list`, `search`, `evidence`, `show` and `supersession`;
  `resolve` and `refs` also take a capability rule ID `<CAP ID>#<slug>`, `evidence` reports per rule the collected
  tests marked `@pytest.mark.contract("<CAP ID>#<slug>")`, merged with the tests of the declared evidence sources
  its selection routes to, and the rule's computed status (`linked`, `unlinked`, `planned` or `partial`; `--status`
  selects by it), counted per area, and `show <ID>` prints one rule's status, cited decisions, entrypoints, tests
  and text, or a Living Spec document's metadata, with the active work of each document and rule capability
  (`CAP-DOCS-contract-evidence`), and `supersession <ID>` lists a decision's replacements and the decisions that replace it;
- the pytest plugin `devkit-contract` (`pytest11` entry point, `adapters/pytest_plugin.py`), which validates
  `contract` markers at collection and warns about invalid ones;
- the auto-selected `docs` bundle and its document rules (`document-reference`, `capability-rule-ids`,
  `decision-supersession`, `id-convention`, `spec-format`, `traceability-link`, `document-summary`,
  `steering-documents`, `ux-links`, `ux-coverage`, `code-entrypoints`);
- the `[tool.docs]` settings (document namespaces and evidence sources) and their config template;
- the `devkit.context_documents` provider (`features/documents/services/context_documents.py`): `devkit get-context`
  lists a registered namespace's mirror of a `docs/`-rooted context directory (`docs/packages/<name>/steering/`)
  when the working directory lies in that package, and names the other namespaces' under `documents_elsewhere`.

It knows no delivery process. devkit-spec builds on it and adds proposals, spec bundles, workflows and the
lifecycle rules; it registers how `devkit docs list` shows proposals under Planning through the
`devkit.docs.status_overlay` entry point, and which proposals and specs are under way per document through the
`devkit.docs.active_work` entry point, which `devkit docs show` (on rule and Living Spec document IDs) and
`devkit docs list --active-work` read. Contracts start at `CAP-DOCS-document-model`; repository documentation
starts at [docs/README.md](../../docs/README.md).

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

## Modules

- `features/documents/`: the document model (`models/`), the index and its memo (`repositories/`), namespaces,
  references and dependencies (`services/`), the active-work overlay (`services/active_work.py`), browsing and search
  (`usecases/`) and the commands (`cli/`).
- `features/governance/`: the document rules' implementations and the services they share.
- `features/evidence/`: contract marker validation, the collected evidence index and its evidence sources
  (`usecases/collect.py`, `services/sources.py`, `repositories/sources.py`), the
  computed rule status (`services/status.py`),
  `devkit docs evidence` and `devkit docs show` (rules and Living Spec documents, with their active work);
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
The docs core bundle ships eleven instructions, eight formal templates, the reference page template, the generic
development subagents `role-worker`, `scout`, `reviewer` and `implementer`, the brief-only `moonshot` subagent, the
model-invocable `orchestration` skill and the `doc-writer` role file.
