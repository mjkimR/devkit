---
id: SPEC-contract-test-marker
title: contract pytest marker with collection-time validation and coverage report
summary: Adds a contract pytest marker that every package suite validates at collection against rule IDs, and a coverage report built from the same collected markers, so test evidence links to single rules.
status: completed
created: 2026-12-03
depends_on:
  - SPEC-capability-rule-ids
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DOCS-contract-evidence
  - CAP-DOCS-document-lookup
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-contract-test-marker] contract pytest marker with collection-time validation and coverage report

## 1. Problem Statement & Motivation

Handed off from proposal PROP-contract-test-marker on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-contract-test-marker`
- Target Docs Blueprint: `PROP-contract-test-marker-target` (Living Spec targets for this plan and reconcile.md)
- Decisions: `ADR-contract-marker-plugin` (plugin home and loading), `ADR-collected-rule-evidence` (evidence source
  and counting). Evidence: `MAT-contract-marker-planning-evidence`.

Capability rules have stable IDs (`SPEC-capability-rule-ids`), but tests that verify a rule do not say which rule they
verify, so evidence gaps cannot be measured. Package suites run from the repository root, through `just test
<module>` and from a package directory, each under a different pytest configuration file, so a marker registered in
one place is not validated everywhere.

This spec adds a `contract` pytest marker naming the rules a test verifies, validated at collection by an always-on
pytest plugin that `devkit-docs` ships (the new capability CAP-DOCS-contract-evidence), and the report
`devkit docs evidence` built from one `pytest --collect-only` run of the same plugin. It is the base that
`PROP-rule-status-lookup` and the backfill proposals of the capability contract status milestone build on.

Examples use fixture IDs (CAP-A-x, CAP-A-x#first) as plain text or inside double-backtick spans, because a
single-backtick span holding a capability ID with a fragment is a rule citation.

## 2. User Stories

- **US-1**: As a developer or agent writing a test, I want to name the capability rules it verifies with
  ``@pytest.mark.contract("CAP-A-x#first")`` and have an unknown or malformed ID fail collection in every suite, so
  that a test's evidence link cannot silently rot.
- **US-2**: As an agent, I want `devkit docs evidence` to list, per rule, the collected tests that count as its
  evidence and the rules with none, so that I can see evidence gaps without running tests.
- **US-3**: As a consumer project that installs `devkit-docs`, I want my suites without `contract` markers to run
  unchanged and a documented opt-out when `contract` is my own marker, so that upgrading does not silently break me.

## 3. Non-Goals

1. **Scope Excluded**: marking existing tests with rule IDs (the backfill proposals); this spec marks only the
   fixtures its own tests need.
2. **Scope Excluded**: computed rule status, the rule lookup and a status report (`PROP-rule-status-lookup`);
   hand-maintained status documents or fields; stored reports, test results or per-rule verification SHAs; a cache
   of the collected index.
3. **Scope Excluded**: blocking checks for rules without tests (missing evidence is data, exit `0`), and a
   `test-affected` selection of marked tests after a docs-only rule rename (the full CI run catches a stale marker).
4. **Scope Excluded**: a static source scan for markers, `required_plugins` in any configuration, a `conftest.py`
   or `-p` loading of the plugin, and a viewer display of evidence.
5. **Scope Excluded**: choosing the release version; the minor bump is applied at release time
   (`ARCH-07-deployment` section 1).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The plugin is always on wherever devkit-docs is installed
- **Given** the workspace environment, where `devkit-docs` declares the `pytest11` entry point `devkit-contract`
  naming `devkit_docs.adapters.pytest_plugin`
- **When** pytest runs in any directory, a devkit project or not, with no configuration naming the plugin
- **Then** the plugin is registered under the name `devkit-contract`, `--contract-index` is a known option and the
  `contract` marker is registered, so a marked test passes `--strict-markers`
- **And** the plugin module imports nothing beyond pytest when it is loaded

### [AC-02] A valid marker collects, in every marker form
- **Given** a devkit project whose capability CAP-A-x has rules ``first`` and ``second`` and declares the alias
  CAP-A-old, and test functions marked with ``contract("CAP-A-x#first")`` as a decorator, on a class, in a module
  ``pytestmark``, in ``pytest.param(marks=...)`` and as ``contract("CAP-A-old#second")``
- **When** pytest collects and runs them
- **Then** collection reports no error and every test runs (exit `0`)

### [AC-03] A malformed marker fails collection with CONTRACT_MARKER_INVALID
- **Given** a module whose tests carry ``contract()``, ``contract("CAP-A-x")`` (no rule fragment),
  ``contract(rule="CAP-A-x#first")``, ``contract(3)`` or ``contract("ADR-a#first")``
- **When** pytest runs the module serially
- **Then** the run reports one collection error of that module whose text names `CONTRACT_MARKER_INVALID`, the
  node ID, the argument and the opt-out `-p no:devkit-contract`; the exit code is non-zero and no test of the run
  executes (an unrelated valid module included)

### [AC-04] An unresolved marker fails collection with the shared resolution code
- **Given** markers naming an unknown capability (``CAP-A-none#first``), an unknown slug (``CAP-A-x#none``) and an
  invalid slug (``CAP-A-x#Bad_Slug``)
- **When** pytest collects them
- **Then** each is a collection error of its module naming `DOCS_ID_UNRESOLVED` or `DOCS_RULE_UNRESOLVED`, the node
  ID, the argument and the opt-out, and the run exits non-zero
- **And** in a Git work tree with no `.devkit/` and no capability documents, a marked test fails with
  `DOCS_ID_UNRESOLVED`
- **And** when the project lookup fails (a `.devkit/` below a Git top level that has none), the marked module's
  collection error names `DEVKIT_ROOT_NESTED`

### [AC-05] A suite without markers is unaffected
- **Given** a directory that is neither a devkit project nor a Git work tree, holding one unmarked passing test
- **When** pytest runs it with the plugin loaded
- **Then** the test passes (exit `0`) and the plugin loads no project or document index

### [AC-06] Validation under pytest-xdist
- **Given** a valid module and a module with an unresolved marker
- **When** pytest runs them with `-n 2`
- **Then** the exit code is non-zero, the output names the code, and no test of the invalid module runs

### [AC-07] The opt-out
- **Given** a consumer project whose test carries its own ``@pytest.mark.contract("anything")`` with
  `-p no:devkit-contract` in its `addopts` and `contract` declared in its `markers`
- **When** pytest runs with `--strict-markers`
- **Then** the test collects and passes without warning or error
- **And** the same marked test collects without warning or error under `-c packages/devkit-dist/pyproject.toml`
  with `-p no:devkit-contract`

### [AC-08] The collected index
- **Given** the AC-02 project plus tests marked for ``first`` that also carry ``skip``, ``xfail`` without a condition,
  ``xfail(True, reason=...)``, ``skipif(True, reason=...)`` and ``skipif("sys.platform == 'x'")``
- **When** pytest runs with `--collect-only --contract-index PATH`
- **Then** `PATH` holds one JSON object listing, under each canonical rule ID (the alias marker under
  CAP-A-x#second), every collected marked node ID with `counted`, `reason` (`skip`, `xfail` or `null`) and
  `conditional`; ``skip`` and unconditional ``xfail`` tests are listed with `counted` false and their reason; every
  ``skipif`` and the conditional ``xfail`` are counted and `conditional` true; and the object carries the number of
  collected items
- **And** `--contract-index PATH` without `--collect-only` is a pytest usage error (exit `4`) and writes no file

### [AC-09] Workspace configuration
- **Given** every `pyproject.toml` with `[tool.pytest.ini_options]` in this repository
- **When** the configuration test reads them
- **Then** each one's `addopts` contains `--strict-markers`, none sets `required_plugins`, only
  `packages/devkit-dist/pyproject.toml` declares a `contract` marker, and `packages/devkit-docs/pyproject.toml`
  declares the `pytest11` entry point `devkit-contract = "devkit_docs.adapters.pytest_plugin"`

### [AC-10] Evidence report in text
- **Given** a fixture project with capability CAP-A-x (rules ``first``, ``second``) and capability CAP-B-y (rule
  ``only``), one test marked for CAP-A-x#first and one unconditional-xfail test marked for CAP-A-x#first
- **When** `devkit docs evidence` runs in it
- **Then** stdout is, in capability ID then rule order, one
  `[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n>]` line per rule (``first`` counted=1
  excluded=1), then `[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 collected=2 head=<commit or ->]`, then
  `[PAGE: total=3 offset=0 limit=20 count=3 next=-]`; the exit code is `0`
- **And** no temporary index file is left behind

### [AC-11] Selection, test lines and paging
- **Given** the AC-10 project
- **When** `devkit docs evidence CAP-A-x#first` runs
- **Then** after its `[RULE_EVIDENCE: ...]` line one
  `[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=<-|skip|xfail> conditional=yes|no]` line follows per
  test; a capability argument selects all its rules without test lines; `--area` keeps capabilities whose `area`
  contains the text; `--uncovered` keeps rules with no counted test; `--limit 1` prints one rule line, `[PAGE: ...]`
  with `next=1` and `[NEXT_CMD: uv run devkit docs evidence ... --offset 1]`; an empty selection prints the summary
  with `rules=0` and `[PAGE: ...]` with `count=0`

### [AC-12] Evidence report in JSON
- **When** `devkit docs evidence --format json` runs on the AC-10 project
- **Then** stdout is one JSON object with `head`, `summary` (`rules`, `covered`, `uncovered`, `collected`), `rules`
  (each `id`, `document`, `tests` with `node`, `counted`, `reason`, `conditional`; `tests` always present), `total`,
  `offset`, `limit`, `next` and `notices`

### [AC-13] Evidence report failures
- **Given** a project whose collection fails (a marker naming an unknown rule)
- **When** `devkit docs evidence` runs
- **Then** it exits `2` with `EVIDENCE_COLLECTION_FAILED`, whose message carries the bounded collection output naming
  the marker's code, and leaves no temporary file
- **And** with `-p no:devkit-contract` in the project's `addopts` it exits `2` with `EVIDENCE_PLUGIN_DISABLED` and
  never re-enables the plugin
- **And** when the interpreter running devkit cannot import pytest it exits `2` with
  `EVIDENCE_COLLECTION_UNAVAILABLE`, whose `[ACTION]` names `uv run devkit docs evidence`
- **And** an `ID` argument that does not resolve exits `2` with `DOCS_ID_UNRESOLVED` or `DOCS_RULE_UNRESOLVED`
  before any collection, and a negative `--limit` or `--offset` with `ARGUMENT_INVALID`

### [AC-14] Living Spec, references and consumer upgrade note
- **Given** this repository after the change
- **When** `uv run devkit rules check` runs
- **Then** it reports no violation, the capability CAP-DOCS-contract-evidence owns the marker, plugin, index and
  command contracts, `CAP-DOCS-document-lookup` names `devkit docs evidence` as out of its scope,
  `ARCH-05-2-components`, the glossary, the reference README, the `devkit-docs` README and the "Upgrading later"
  bullets of `guides/INSTALL_GUIDE.md` carry the target-document changes, and `.devkit/architecture.toml` declares
  the `evidence` feature with its two feature dependencies

## 5. Source decisions

- `ADR-contract-marker-plugin`: plugin home (`devkit_docs.adapters.pytest_plugin`, `pytest11` `devkit-contract`),
  always-on activation, lazy project loading, collection errors and their codes, the opt-out, no
  `required_plugins`, `--strict-markers` everywhere, the marker declared only in `devkit-dist`, the consumer
  migration note.
- `ADR-collected-rule-evidence`: `--contract-index` from one `--collect-only` run as the only evidence source, the
  counting rule by mark form, canonical IDs, the `devkit_docs.features.evidence` feature.

Sequencing: depends on `SPEC-capability-rule-ids`; precedes `PROP-rule-status-lookup` and the backfill proposals.

## 6. Assumptions

- The proposal premises hold at the handoff base: rule IDs resolve through `DocumentIndex.lookup_rule`, no test
  carries a `contract` marker, no package declares a `pytest11` entry point, and the ten pytest sections (root and
  nine packages) set `--import-mode=importlib` without `--strict-markers` or `required_plugins`.
- The collection error is reported from `pytest_collection_modifyitems` as a failed collect report of the item's
  module (its parent `pytest.Module`, else the item itself), and the module's items are removed; pytest then stops
  before running tests because the session counts the error. This keeps class, module and parametrized markers in
  one place, since a module's collect report does not yet hold the methods of its classes.
- Each distinct `(node ID, argument)` problem is one line of its module's error; a marker argument that is not a rule
  ID form (no `#`, or a prefix other than `CAP`) is `CONTRACT_MARKER_INVALID`, so only the CAP grammar reaches
  resolution.
- `collected` in the summary and the index is the number of items the collection gathered (marked or not), so an
  empty test tree shows `collected=0`.
- `devkit docs evidence` without an `ID` selects every capability the index holds except browsing-historical ones
  (`DocumentIndex.is_browsing_historical`), as `devkit docs list` does; an `ID` naming a document of another kind is
  `ARGUMENT_INVALID`. Rules are ordered by capability ID, then rule order in the document; a rule named twice is
  shown once.
- `head` is `git rev-parse HEAD` of the workspace root, `null` (`-` in text) outside Git or before the first commit.
- The collection command is `<interpreter> -m pytest --collect-only -q --contract-index <file>` with the workspace
  root as its working directory; the project's `addopts` apply. `EVIDENCE_PLUGIN_DISABLED` is recognized from
  pytest's usage-error exit `4` naming `--contract-index` as unrecognized. The advisory of
  `EVIDENCE_COLLECTION_FAILED` keeps the last 40 lines of the combined output.
- The error codes `CONTRACT_MARKER_INVALID`, `EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_COLLECTION_UNAVAILABLE` and
  `EVIDENCE_PLUGIN_DISABLED` are defined in the `evidence` feature's models as `DocsError` subclasses and documented
  in CAP-DOCS-contract-evidence.
