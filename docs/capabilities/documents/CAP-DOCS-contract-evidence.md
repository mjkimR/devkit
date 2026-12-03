---
id: CAP-DOCS-contract-evidence
title: Contract Markers and Rule Evidence
summary: "Defines the contract pytest marker that names the capability rules a test verifies, its collection-time validation by the always-on devkit-contract plugin of devkit-docs, the collected evidence index and devkit docs evidence, which reports per rule the collected tests that count as its evidence."
area: documents
status: active
entrypoints:
  - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/
created_at: 2026-12-03
---

# [CAP-DOCS-contract-evidence] Contract Markers and Rule Evidence

## 1. Summary

A test names the capability rules it verifies with the `contract` pytest marker, written with rule IDs
`<CAP ID>#<slug>` (`CAP-DOCS-document-model` section 3.6). The `devkit-contract` plugin that `devkit-docs` ships
validates every marker when pytest collects, in every run of an environment that installs `devkit-docs`, and
writes the collected markers as an index when asked. `devkit docs evidence` builds its report from that index alone,
so the evidence it shows is exactly what collection validated (`ADR-contract-marker-plugin`,
`ADR-collected-rule-evidence`). Missing evidence is data: no check blocks a rule without tests.

## 2. Scope & Boundary

- **In-Scope**: the marker form, the plugin and its activation, validation at collection, the opt-out, the
  `--contract-index` option and its index, the counting of skipped and expected-to-fail tests, the workspace pytest
  configuration and `devkit docs evidence`.
- **Out-of-Scope** (Non-Goals):
  - Rule IDs, their grammar and their resolution: `CAP-DOCS-document-model`; `devkit docs resolve` and `refs`:
    `CAP-DOCS-document-lookup`.
  - Computed rule status and a rule lookup that combines it with evidence. Scope Excluded: this capability reports
    collected tests only. When to Reconsider: when a status proposal is accepted.
  - Test results, stored reports, per-rule verification commits and a cache of the index. Scope Excluded: the index
    exists only as the file one collection run writes.
  - Code coverage: `just test-cov` (`docs/development/setup.md`).

## 3. Business Rules & Policies

### 3.1 Marker and plugin

1. **Marker form**: a test MUST name the rules it verifies with `pytest.mark.contract(...)` holding one or more rule
   IDs as positional strings and no keyword argument. The marker MAY sit on a function, a class, a module
   `pytestmark` or a `pytest.param`; every form counts the same.
2. **Plugin**: `devkit-docs` MUST register the plugin `devkit_docs.adapters.pytest_plugin` under pytest's `pytest11`
   entry-point group as `devkit-contract`, so every pytest run of an environment that installs `devkit-docs` loads
   it.
3. **Activation**: the plugin MUST be active in every pytest run that loads it, consumer projects included, with no
   configuration condition; it registers the `contract` marker and the `--contract-index` option. It MUST NOT load
   the project or its document index until a collected item carries the marker, so a suite without markers is
   unaffected, even outside a devkit project or a Git work tree.
4. **Validation at collection**: IF a collected item carries a `contract` marker with no argument, a keyword
   argument, a non-string argument or an argument that is not a rule ID (a document ID without a rule fragment
   included), THEN the run MUST fail collection with `CONTRACT_MARKER_INVALID`; IF an argument does not resolve,
   THEN with the shared resolution's code (`DOCS_ID_UNRESOLVED` or `DOCS_ID_DUPLICATE` for its document part,
   `DOCS_RULE_UNRESOLVED` or `DOCS_RULE_DUPLICATE` for its rule part). The failure is a collection error of the
   item's module naming the code, the node ID and the argument; the run exits non-zero and the module's tests do
   not run (serially no test runs; under `pytest-xdist` other modules may still run). The project is the devkit
   project containing pytest's `rootpath`, found as `devkit docs` commands find it; in a project with no capability
   documents every argument fails with `DOCS_ID_UNRESOLVED`, and a failing project lookup (for example
   `DEVKIT_ROOT_NESTED`) is a collection error of the marked module carrying that code.
   `packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py`
5. **Canonical IDs**: an argument written with a document alias MUST resolve to the rule of the current document
   through the same resolution as `devkit docs resolve`, and the index lists it under that canonical ID.
6. **Opt-out**: a project whose tests use `contract` as a marker of its own MUST be able to turn the plugin off with
   `-p no:devkit-contract` in its pytest `addopts` (or by turning plugin autoloading off) and then declares the
   marker in its own `markers`. Every collection error of rule 4 MUST name this opt-out as the fix for a
   project-owned `contract` marker.

### 3.2 Collected index

1. **Collected index**: WHEN pytest runs with `--collect-only --contract-index PATH`, the plugin MUST write one JSON
   object to `PATH` after the collection: the number of collected items and, per canonical rule ID, the collected
   node IDs with their counting fields (4.4). Only this option writes it; nothing stores it.
2. **Index needs collect-only**: IF `--contract-index` is given without `--collect-only`, THEN pytest MUST stop with
   a usage error (exit `4`) and write no file.
3. **Counted tests**: a collected marker test MUST count as evidence unless it carries a `skip` mark or an `xfail`
   mark with no condition argument, judged by the mark's form, never by an evaluated condition; every `skipif` and
   every conditional `xfail` counts and is reported `conditional`. Excluded tests stay in the index with `reason`
   `skip` or `xfail`. No test result is read. A skip called inside a test body is invisible to collection, and the
   test counts.

### 3.3 `devkit docs evidence [ID]...`

1. **Evidence report**: `devkit docs evidence` MUST obtain the index only by running `python -m pytest
   --collect-only -q --contract-index <temporary file>` with its own interpreter from the workspace root under the
   project's pytest configuration, and MUST delete the temporary file before exiting. pytest exit `0` or `5` (no
   tests collected) yields the report; any other exit, or an unreadable index, is `EVIDENCE_COLLECTION_FAILED`
   carrying the last 40 lines of the collection output.
2. **Plugin disabled**: IF pytest rejects `--contract-index` as an unrecognized argument (the project turned the
   plugin off), THEN the command MUST report `EVIDENCE_PLUGIN_DISABLED` and MUST NOT re-enable the plugin.
3. **Collection unavailable**: IF the interpreter running devkit cannot import pytest, THEN the command MUST report
   `EVIDENCE_COLLECTION_UNAVAILABLE` without running anything.
4. **Selection**: an `ID` argument MUST be a capability ID (all its rules) or a rule ID (that rule), resolved before
   any collection runs; without `ID` every capability that is not historical or of a terminal status is selected,
   whatever its namespace.
   `--area` keeps capabilities whose `area` contains the text (case-insensitive), `--uncovered` the rules with no counted test. Rules
   are reported in capability ID order, then in document order, each once.
5. **Missing evidence is data**: WHEN the report is produced, the command MUST exit `0`, whatever the number of
   uncovered rules.

### 3.4 Workspace configuration

1. **Workspace configuration**: in this repository every `[tool.pytest.ini_options]` MUST add `--strict-markers`
   and none sets `required_plugins`; only `packages/devkit-dist/pyproject.toml` declares the `contract` marker in
   `markers`, so `just test-dist` (no `devkit-docs`) accepts its markers unvalidated while every workspace run,
   `devkit-dist` package runs included, loads the plugin and validates them. A `contract` marker in any other
   configuration's run without the plugin fails collection as an unregistered marker.
   `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`

## 4. Interfaces & Data Contracts

### 4.1 Marker and plugin options

```python
@pytest.mark.contract("CAP-X-name#rule-slug", "CAP-X-name#other-rule")
def test_behavior(): ...
```

| Item | Value |
| --- | --- |
| Entry point | `[project.entry-points.pytest11] devkit-contract = "devkit_docs.adapters.pytest_plugin"` |
| Option | `--contract-index PATH` (with `--collect-only` only) |
| Opt-out | `-p no:devkit-contract` in `addopts`, or `PYTEST_DISABLE_PLUGIN_AUTOLOAD` |

A collection error reads `ERROR collecting <module>`, then the header line
`devkit-contract: invalid contract markers in <module>`, one line per invalid argument
`<CODE> <node ID> argument=<argument>: <message>`, each followed by an indented `fix: <fix>` line, and the opt-out
sentence last.

### 4.2 Command

```text
devkit docs evidence [ID]... [-a/--area TEXT] [--uncovered] [-n/--limit N] [--offset N] [-w ROOT]
    [--format text|json] [-q] [-v] [--strict]
```

`--limit` defaults to `20` (`0` for all). The project's pytest configuration selects the test paths; they are not
an option.

### 4.3 Text output

```text
[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n>]
[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no]
[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> collected=<n> head=<commit>]
[PAGE: total=<n> offset=<n> limit=<n> count=<n> next=<n|->]
[NEXT_CMD: uv run devkit docs evidence ... --offset <n>]
```

One `[RULE_EVIDENCE: ...]` line per rule of the page; `[EVIDENCE_TEST: ...]` lines follow only a rule an `ID`
argument named. `[EVIDENCE_SUMMARY: ...]` covers the whole selection: `covered` rules have at least one counted
test, `collected` is the number of items the collection gathered and `head` the workspace commit (`-` outside Git).
`[PAGE: ...]` and `[NEXT_CMD: ...]` follow `ARCH-08-1-agent-output` section 3; an empty selection still prints the
summary with `rules=0` and `[PAGE: ...]` with `count=0`.

### 4.4 JSON and index

`--format json` prints one object:
`{"head", "summary": {"rules", "covered", "uncovered", "collected"}, "rules": [{"id", "document", "tests":
[{"node", "counted", "reason", "conditional"}]}], "total", "offset", "limit", "next", "notices"}`; `tests` is
always present.

The `--contract-index` file is one object `{"version": 1, "collected": <n>, "rules": {"<rule ID>": [{"node",
"counted", "reason", "conditional"}]}}`, rules under their canonical IDs and tests in collection order;
`devkit_docs.features.evidence.usecases.collect` returns it to later reports.

### 4.5 Exit codes

`0` when the report is produced, uncovered rules included; `2` on any error code below. Warnings exit `0` (`1` under
`--strict`). A pytest run with an invalid marker exits non-zero (`2` serially, as any collection error).

### 4.6 Error codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `CONTRACT_MARKER_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.ContractMarkerInvalidError` | Collection: a `contract` marker with no argument, a keyword argument, a non-string argument or an argument that is not a rule ID (3.1 rule 4). |
| `EVIDENCE_COLLECTION_FAILED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionFailedError` | `evidence`: pytest exited other than `0` or `5`, or wrote no readable index; the message carries the bounded output, including any `CONTRACT_MARKER_INVALID` or `DOCS_*` lines. |
| `EVIDENCE_PLUGIN_DISABLED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidencePluginDisabledError` | `evidence`: the project runs pytest with `-p no:devkit-contract` or autoload off; `[ACTION]` says the project opted out of contract evidence and that removing the opt-out collects it. |
| `EVIDENCE_COLLECTION_UNAVAILABLE` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionUnavailableError` | `evidence`: pytest cannot be imported by the interpreter running devkit; `[ACTION]` names `uv run devkit docs evidence`. |
| `DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE` | `ERROR` | `devkit_docs.base.errors` | Collection: an unresolved marker argument; `evidence`: an unresolved `ID` argument (`CAP-DOCS-document-lookup` 4.5). |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | `evidence`: a negative `--limit` or `--offset`, or an `ID` naming a document that is not a capability. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `devkit_docs.base.errors.DocumentInvalidWarning` | `evidence`: a file the index left out. |

## 5. Example

A workspace with capability CAP-A-x (rules First and Second) and these tests:

```python
@pytest.mark.contract("CAP-A-x#first")
def test_one(): ...

@pytest.mark.xfail(reason="not yet")
@pytest.mark.contract("CAP-A-x#first")
def test_two(): ...
```

`uv run devkit docs evidence CAP-A-x` prints:

```text
[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0]
[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0]
[EVIDENCE_SUMMARY: rules=2 covered=1 uncovered=1 collected=2 head=0308f4ab4c2e...]
[PAGE: total=2 offset=0 limit=20 count=2 next=-]
```

and `--format json` prints the same report as
`{"head": "0308f4ab4c2e...", "summary": {"rules": 2, "covered": 1, "uncovered": 1, "collected": 2}, "rules":
[{"id": "CAP-A-x#first", "document": "CAP-A-x", "tests": [{"node": "tests/test_a.py::test_one", "counted": true,
"reason": null, "conditional": false}, {"node": "tests/test_a.py::test_two", "counted": false, "reason": "xfail",
"conditional": false}]}, {"id": "CAP-A-x#second", "document": "CAP-A-x", "tests": []}], "total": 2, "offset": 0,
"limit": 20, "next": null, "notices": []}`.
