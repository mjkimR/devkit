---
id: PROP-contract-test-marker-target
title: Contract marker and rule evidence target blueprint
summary: "Plans the Living Spec, architecture and configuration changes for the contract pytest marker, its collection-time validation and the devkit docs evidence report."
status: draft
proposal: PROP-contract-test-marker
targets:
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/steering/glossary.md
  - file: docs/development/reference/README.md
  - file: packages/devkit-docs/README.md
  - file: .devkit/architecture.toml
---

# [PROP-contract-test-marker-target] Contract marker and rule evidence target blueprint

The future contract for `PROP-contract-test-marker`; owner documents stay unchanged during Planning. Decisions:
`PADR-contract-marker-plugin` (plugin home and loading) and `PADR-collected-rule-evidence` (evidence source and
counting). Rule IDs, their grammar, resolution and the codes `DOCS_RULE_UNRESOLVED` and `DOCS_RULE_DUPLICATE` come
from `PROP-capability-rule-ids`; this blueprint uses them as that proposal delivers them. A rule ID is written here
as `<CAP ID>#<slug>`.

## 1. New capability CAP-DOCS-contract-evidence (planned)

Path: `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, area `documents`, status `active`. It owns the
marker contract, collection-time validation, the collected evidence index and the `devkit docs evidence` command.
`PROP-rule-status-lookup` later adds computed status on top of it.

Business rules (bold names give the rule IDs):

1. **Marker form**: a test names the rules it verifies with `pytest.mark.contract("<CAP ID>#<slug>", ...)`: one or
   more positional rule IDs as strings, no keyword arguments. A marker may sit on a function, class, module
   `pytestmark` or `pytest.param`; every form counts the same.
2. **Plugin**: `devkit-docs` registers the plugin `devkit_docs.adapters.pytest_plugin` under pytest's `pytest11`
   entry-point group as `devkit-contract`. WHILE `devkit-docs` is installed, every pytest run of that environment
   loads it, whatever its configuration file.
3. **Inert without markers**: the plugin MUST register the `contract` marker and MUST NOT load the document index
   until a collected item carries the marker.
4. **Validation at collection**: WHEN a collected item carries a `contract` marker whose argument is not a string,
   names a document without a rule fragment, carries a keyword argument or has no argument, the run MUST fail
   collection with `CONTRACT_MARKER_INVALID`; WHEN an argument does not resolve to a rule, with
   `DOCS_RULE_UNRESOLVED`. The failure names the node ID and the argument, and no test runs, serially or under
   `pytest-xdist`.
5. **Canonical IDs**: an argument written with a document alias resolves to the rule of the current document,
   through the same resolution as `devkit docs resolve`.
6. **Collected index**: WHEN pytest runs with `--contract-index PATH`, the plugin MUST write one JSON object to
   `PATH` after a complete collection: the collected node IDs per canonical rule ID with their counting fields.
   Only this option writes it; nothing stores it.
7. **Counted tests**: a collected marker test counts as evidence unless it carries an unconditional skip (`skip`,
   or `skipif` with a literal true condition) or any `xfail` mark; a `skipif` with a runtime condition counts and is
   reported `conditional`. Excluded tests stay in the index with `reason` `skip` or `xfail`. No test result is read.
8. **Evidence report**: `devkit docs evidence` MUST obtain the index only by running `python -m pytest
   --collect-only --contract-index <temporary file>` with its own interpreter from the workspace root under the
   project's pytest configuration, and MUST delete the temporary file before exiting.
9. **Workspace configuration**: in this repository every `[tool.pytest.ini_options]` adds `--strict-markers`; all
   but `devkit-dist` set `required_plugins = ["devkit-docs"]`; `devkit-dist` declares the `contract` marker in
   `markers` so its dist-only run accepts markers without validating them. Enforced by a configuration test in
   `packages/devkit-docs/tests/`.

Interface section (4.x):

- **Command**: `devkit docs evidence [OPTIONS] [ID]...`. `ID` is a capability ID (all its rules) or a rule ID (that
  rule, with its tests listed in text output). Options: `-a/--area TEXT` (capabilities whose `area` contains the
  text, as `docs list`), `--uncovered` (only rules with no counted test), `-n/--limit` (default 20, `0` for all) and
  `--offset`, `-w/--workspace-root`, `--format [text|json]`, and the shared `-q`, `-v`, `--strict`. Paths of the
  test tree are not an option: the project's pytest configuration selects them.
- **Text output** (`ARCH-08-1-agent-output` 3): per rule in document then rule order,
  `[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n>]`; when the argument named that rule, one
  `[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=<-|skip|xfail> conditional=yes|no]` per test;
  then `[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> collected=<n> head=<commit>]` over the whole
  selection, then the shared `[PAGE: ...]` and `[NEXT_CMD: ...]` lines. An empty selection still prints the
  summary line (`rules=0`) and `[PAGE: ...]` with `count=0`.
- **JSON output** (`ARCH-08-1-agent-output` 4): one compact object
  `{"head","summary":{"rules","covered","uncovered","collected"},"rules":[{"id","document","tests":[{"node","counted","reason","conditional"}]}],"page":{"total","offset","limit","count","next"},"notices":[]}`;
  `tests` is always present in JSON.
- **Exit codes**: `0` when the report is produced, uncovered rules included (missing evidence is data, not a
  failure; no blocking check for rules without tests). `2` on `EVIDENCE_COLLECTION_FAILED` (pytest collection ended
  with an error or interruption; the advisory carries the bounded collection output, including any
  `CONTRACT_MARKER_INVALID` or `DOCS_RULE_UNRESOLVED` lines), `EVIDENCE_COLLECTION_UNAVAILABLE` (pytest cannot be
  imported by the interpreter running devkit; `[ACTION]` run it through the project environment,
  `uv run devkit docs evidence`), `DOCS_RULE_UNRESOLVED` or the lookup's existing not-found code for an `ID`
  argument, and `ARGUMENT_INVALID` for a bad `--limit` or `--offset`.
- **Library**: `devkit_docs.features.evidence.usecases` exposes the collection use case that returns the index;
  later proposals call it rather than reading markers themselves. It joins `public_modules` only when a package
  other than `devkit-docs` imports it.

Example section: a workspace with one marked test and one xfail test for the same rule, its text output and JSON.

## 2. `CAP-DOCS-document-lookup`

Section 2 (scope) names `devkit docs evidence` as owned by CAP-DOCS-contract-evidence, so the lookup commands keep
their contracts unchanged.

## 3. `ARCH-05-2-components`

- 1.1 Package Layout: docs owns `adapters/pytest_plugin.py` beside `adapters/cli.py`, the pytest transport for the
  `evidence` feature; it stays above application layers and calls use cases.
- 1.2 Layering Rules: pytest's `pytest11` joins the entry-point groups list as an external group `devkit-docs`
  registers; adapters include the pytest plugin among those that invoke use cases.
- The `devkit_docs` package row of the component table names the `evidence` feature.

## 4. `.devkit/architecture.toml`

- `devkit_docs` `features` gains `evidence`;
  `feature_dependencies.evidence = ["devkit_dist.features.project", "devkit_docs.features.documents"]`.
- No `public_modules` change in this proposal (see 1, Library).

## 5. Glossary (`docs/steering/glossary.md`)

New term **Contract marker**: the `contract` pytest marker naming the capability rules a test verifies; owner
CAP-DOCS-contract-evidence; excludes test results and the rule phase `contract` of `CAP-GOV-rules-engine`;
rejected synonyms: evidence tag, rule tag; code identifiers `pytest.mark.contract`, `--contract-index`,
`devkit-contract`.

## 6. Configuration (`[tool.pytest.ini_options]` only, plus one entry point)

| File | Change |
| --- | --- |
| `pyproject.toml` (root) | `--strict-markers` in `addopts`; `required_plugins = ["devkit-docs"]` |
| `packages/devkit-advisory`, `-cli`, `-core`, `-docs`, `-mcp`, `-spec`, `-viewer`, `packages/devkit` `pyproject.toml` | same two lines |
| `packages/devkit-dist/pyproject.toml` | `--strict-markers`; `markers = ["contract(*rule_ids): capability rules this test verifies"]`; no `required_plugins` |
| `packages/devkit-docs/pyproject.toml` | also `[project.entry-points.pytest11] devkit-contract = "devkit_docs.adapters.pytest_plugin"` |

devkit-adaptive, devkit-catalog, devkit-starter and `tools/devkit-dev` have no pytest section and inherit the root
file; they gain none.

## 7. References and READMEs

- `docs/development/reference/README.md`: the `devkit_docs` row adds CAP-DOCS-contract-evidence.
- `packages/devkit-docs/README.md`: the `evidence` feature and the pytest plugin in its module map.

## 8. Design, domain and operations

Unaffected. The design and domain documents cover only the `delivery` and `distribution` areas, and none describes
document lookup or test configuration. No operations document routes pytest runs or document lookup (the five
cover assignment attention, distribution sync, host hooks, MCP refusals and search routing). CI keeps running the
existing suites, which now validate markers at collection; no workflow file changes.
