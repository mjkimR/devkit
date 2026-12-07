---
id: ADR-collected-rule-evidence
title: Rule evidence comes from one pytest collection
summary: "For rule evidence that matches what collection validates, we build the evidence index only from a pytest --collect-only run with the contract plugin and count a test unless it carries skip or an unconditional xfail, accepting a few seconds of collection per report."
proposal: SPEC-contract-test-marker
status: accepted
created_at: 2026-12-03
---

# [ADR-collected-rule-evidence] Rule evidence comes from one pytest collection

Superseded in part by `ADR-warning-contract-validation`: Decision Outcome clause 1, the index contents, which gain `invalid`.
Its collection, counting and canonical-ID clauses remain in force.

Superseded in part by `ADR-external-evidence-sources`: decisions 1, 3 and 4, so configured evidence sources also write the index format, the evidence report merges them with the pytest collection, and the counting of decision 4 applies to the pytest collection while a source's counting fields are taken as written.

## 1. Context & Problem Statement

The user decided that the collected marker index is the sole evidence source, built by the same collection that
validates the IDs, and that test results are never fetched or stored (`SPEC-contract-test-marker`). The evidence
report of this proposal, the rule lookup and per-area status of `SPEC-rule-status-lookup` and the reconcile check of
`SPEC-reconcile-rule-evidence` all need that index. pytest attaches markers through decorators, a module or class
`pytestmark`, parametrize `pytest.param(marks=...)` and plugins, so a source scan cannot see the same set as
collection.

A marked test can also be skipped or expected to fail. Rule status counts a rule `implemented` when at least one
collected marker test exists (`SPEC-rule-status-lookup`, direction 3), so a test that never runs, or that is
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
`implemented`); count none carrying any skip mark (drops platform `skipif` tests that run in CI); count unless the
mark's form excludes it: `skip`, or `xfail` with no condition (selected). Evaluating conditions is not possible:
a boolean condition is evaluated at import, so the mark holds only `True` or `False` and the count would depend on the
host.

## 4. Decision Outcome

Chosen option: A, because only the collecting hooks see every marker form the validation sees (agreement driver),
and collection runs no test (no-results driver).

1. The plugin's `--contract-index PATH` option writes the index of the completed collection as JSON to `PATH`: the
   collected node IDs per canonical rule ID, with each test's counting fields. Nothing else writes or stores it.
   → CAP-DOCS-contract-evidence (planned) rule "Collected index" (MUST).
2. `--contract-index` requires `--collect-only` (a usage error otherwise); `pytest-xdist` disables itself under
   `--collect-only`, so one process collects every item. → CAP-DOCS-contract-evidence (planned) rule "Collected
   index" (MUST).
3. `devkit docs evidence` runs `python -m pytest --collect-only` with the interpreter running devkit, from the
   workspace root and with the project's own pytest configuration, writes the index to a temporary file outside the
   workspace and deletes it after reading. pytest exit `0` and `5` (no tests collected) both yield a report; any
   other exit is `EVIDENCE_COLLECTION_FAILED`. → CAP-DOCS-contract-evidence (planned) rule "Evidence report" (MUST).
4. A collected test counts as evidence unless it carries a `skip` mark or an `xfail` mark with no condition
   argument, decided from the mark's form and never from an evaluated condition; every `skipif` and every `xfail`
   with a condition counts and is flagged `conditional`. Excluded tests stay in the index with their reason. Skips called inside a test body are invisible
   to collection and count. → CAP-DOCS-contract-evidence (planned) rule "Counted tests" (MUST).
5. Rule IDs in the index are canonical: a marker written with a document alias resolves to the current document ID
   through the same resolution `devkit docs resolve` uses, whatever rename policy `SPEC-capability-rule-ids`
   settles.
6. The evidence services live in the new `devkit_docs.features.evidence` feature, which the later lookup, status
   report and reconcile check reuse instead of extracting markers again.

## 5. Consequences

- Good: one source of truth; a marker that collection accepted is exactly the evidence the report shows.
- Good: a `skip` or unconditional `xfail` cannot promote a rule, and the same tree gives the same evidence on every
  host.
- Bad: a `skipif` that is true on every CI host still counts; the `conditional` flag shows it.
- Bad: every report pays a full collection (2-9 s here); a per-rule lookup in `SPEC-rule-status-lookup` pays it too
  unless that proposal adds a cache keyed by the test tree.
- Bad: the report needs pytest and the project's test dependencies in the environment running devkit; a devkit
  installed as a standalone tool reports `EVIDENCE_COLLECTION_UNAVAILABLE`.
- Follow-up: `SPEC-rule-status-lookup` reuses the `evidence` feature for lookup and status (trigger: its Planning).

## 6. Confirmation

- `pytester` tests: `--contract-index` lists decorator, class, module `pytestmark` and `pytest.param` markers; it
  excludes `skip` and unconditional `xfail` with reasons, flags boolean and string `skipif` and conditional `xfail`
  as conditional; `--contract-index` without `--collect-only` is a usage error.
- Integration tests of `devkit docs evidence` against a fixture workspace: counts, node IDs, a collection failure
  reported as `EVIDENCE_COLLECTION_FAILED`, an empty test tree reported with `collected=0`, and no index file
  left behind.
