---
id: PADR-collected-rule-evidence
title: Rule evidence comes from one pytest collection
summary: "For rule evidence that matches what collection validates, we build the evidence index only from a pytest --collect-only run with the contract plugin and count a test unless it is statically skipped or xfail, accepting a few seconds of collection per report."
proposal: PROP-contract-test-marker
status: draft
created_at: 2026-12-03
---

# [PADR-collected-rule-evidence] Rule evidence comes from one pytest collection

## 1. Context & Problem Statement

The user decided that the collected marker index is the sole evidence source, built by the same collection that
validates the IDs, and that test results are never fetched or stored (`PROP-contract-test-marker`). The evidence
report of this proposal, the rule lookup and per-area status of `PROP-rule-status-lookup` and the reconcile check of
`PROP-reconcile-rule-evidence` all need that index. pytest attaches markers through decorators, a module or class
`pytestmark`, parametrize `pytest.param(marks=...)` and plugins, so a source scan cannot see the same set as
collection.

A marked test can also be skipped or expected to fail. Rule status counts a rule `implemented` when at least one
collected marker test exists (`PROP-rule-status-lookup`, direction 3), so a test that never runs, or that is
declared not to pass, would make an unbuilt rule look implemented.

At the Planning head a full `pytest --collect-only -q` collects 7519 items in 8.4 s cold and 1.9 s warm on the
Planning machine (`MAT-contract-marker-planning-evidence`).

## 2. Decision Drivers

- The index equals what collection validated: no marker form counted by one and missed by the other.
- No test runs and no stored results.
- A rule is not shown implemented by a test that is declared never to run or never to pass.
- Reusable by the later lookup, status report and reconcile check without a second extraction.

## 3. Considered Options

| Option | Agreement with validation | Cost |
| --- | --- | --- |
| A. `pytest --collect-only` with the plugin writing the index (selected) | Exact: the same hooks validate and record | 2-9 s per report; needs pytest in the project environment |
| B. Static source scan for `pytest.mark.contract(...)` | Misses `pytestmark`, `pytest.param` marks, aliases and helper decorators; counts dead code | Fast |
| C. Scan with collection as a check | Two extractions to keep equal | Both costs |

Skipped and xfail tests: count all collected tests (simple, but an unconditional skip or an xfail inflates
`implemented`); count none carrying any skip mark (drops platform `skipif` tests that run in CI); count unless
statically skipped or xfail (selected).

## 4. Decision Outcome

Chosen option: A, because only the collecting hooks see every marker form the validation sees (agreement driver),
and collection runs no test (no-results driver).

1. The plugin's `--contract-index PATH` option writes the index of the completed collection as JSON to `PATH`: the
   collected node IDs per canonical rule ID, with each test's counting fields. Nothing else writes or stores it.
   → CAP-DOCS-contract-evidence (planned) rule "Collected index" (MUST).
2. The index is produced from one complete collection in a single process; a run that distributes collection
   (`pytest-xdist`) still yields one index for all collected items. → CAP-DOCS-contract-evidence (planned) rule
   "Collected index" (MUST).
3. `devkit docs evidence` runs `python -m pytest --collect-only` with the interpreter running devkit, from the
   workspace root and with the project's own pytest configuration, writes the index to a temporary file outside the
   workspace and deletes it after reading. → CAP-DOCS-contract-evidence (planned) rule "Evidence report" (MUST).
4. A collected test counts as evidence unless it carries an unconditional `skip` mark (`skip`, or `skipif` with a
   literal true condition) or any `xfail` mark; a `skipif` with a runtime condition counts and is flagged
   `conditional`. Excluded tests stay in the index with their reason. Skips called inside a test body are invisible
   to collection and count. → CAP-DOCS-contract-evidence (planned) rule "Counted tests" (MUST).
5. Rule IDs in the index are canonical: a marker written with a document alias resolves to the current document ID
   through the same resolution `devkit docs resolve` uses, whatever rename policy `PROP-capability-rule-ids`
   settles.
6. The evidence services live in the new `devkit_docs.features.evidence` feature, which the later lookup, status
   report and reconcile check reuse instead of extracting markers again.

## 5. Consequences

- Good: one source of truth; a marker that collection accepted is exactly the evidence the report shows.
- Good: `xfail` and unconditional skips cannot promote a rule.
- Bad: every report pays a full collection (2-9 s here); a per-rule lookup in `PROP-rule-status-lookup` pays it too
  unless that proposal adds a cache keyed by the test tree.
- Bad: the report needs pytest and the project's test dependencies in the environment running devkit; a devkit
  installed as a standalone tool reports `EVIDENCE_COLLECTION_UNAVAILABLE`.
- Follow-up: `PROP-rule-status-lookup` reuses the `evidence` feature for lookup and status (trigger: its Planning).

## 6. Confirmation

- `pytester` tests: `--contract-index` lists decorator, class, module `pytestmark` and `pytest.param` markers; it
  excludes `skip` and `xfail` with reasons and flags `skipif` as conditional; the index of a `-n 2` run equals the
  serial one.
- Integration tests of `devkit docs evidence` against a fixture workspace: counts, node IDs, a collection failure
  reported as `EVIDENCE_COLLECTION_FAILED` and no index file left behind.
