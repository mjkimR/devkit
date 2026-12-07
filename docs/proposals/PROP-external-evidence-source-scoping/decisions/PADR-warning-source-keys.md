---
id: PADR-warning-source-keys
title: Evidence source keys warn when invalid
summary: For a source index key that is not a rule ID, does not resolve or lies outside the source's scope, we drop the key and warn EVIDENCE_MARKER_INVALID instead of failing the report, to treat a stale frontend tag like a stale pytest marker, accepting that only a strict run fails on it.
proposal: PROP-external-evidence-source-scoping
supersedes: [ADR-external-evidence-sources, ADR-evidence-source-failure]
status: draft
created_at: 2026-12-07
---

# [PADR-warning-source-keys] Evidence source keys warn when invalid

## 1. Context & Problem Statement

`devkit docs evidence` fails with `EVIDENCE_SOURCE_FAILED` (exit `2`) when a source's index holds a `rules` key that
is not a rule ID or does not resolve (`ADR-external-evidence-sources` clause 3, `ADR-evidence-source-failure`
clause 1). Clause 3 chose that for parity with the pytest path, where an invalid `contract` marker failed collection.
The warning validation decision of `SPEC-opt-in-contract-evidence` (a dependency, landing first) ends that parity on
the pytest side: an invalid or unresolved marker argument drops its link, the index lists it under `invalid` (a list a
source's index may omit), and `devkit docs evidence` warns `EVIDENCE_MARKER_INVALID` per item while still reporting.
That proposal leaves the source keys failing until this one decides. This proposal also adds a third invalid key: a
key outside a scoped source's `capabilities` (`PADR-scoped-evidence-sources`).

## 2. Decision Drivers

- An invalid link has one meaning and one code, whichever runner wrote it (`ARCH-08-1-agent-output`).
- A stale link never counts, so no status rests on it.
- One renamed rule never blocks the whole report: links are opt-in under `MS-living-spec-status-simplification`.
- A caller that needs every link valid (CI) still fails on it.

## 3. Considered Options

| Option | One code per meaning | Cost |
| --- | --- | --- |
| A. Drop each invalid, unresolved or out-of-scope source key and warn `EVIDENCE_MARKER_INVALID` per key; the report continues (selected) | Yes | A stale tag fails only under `--strict` |
| B. Keep failing with `EVIDENCE_SOURCE_FAILED` | No: a frontend link fails where a pytest link warns | One stale tag blocks every local report |
| C. A separate source warning code | No: two codes for one fact | One more code for consumers |

## 4. Decision Outcome

Chosen option: A, because an invalid link then reads the same from pytest and from a source (one-code driver), the
dropped key counts for no rule (status driver), the report continues (opt-in driver), and the CI step's `--strict`
fails on the warning (strict driver).

Supersedes in part `ADR-external-evidence-sources`: decision 3, so an invalid, unresolved or out-of-scope source key is dropped and warned as `EVIDENCE_MARKER_INVALID` instead of failing inside `EVIDENCE_SOURCE_FAILED`.
Supersedes in part `ADR-evidence-source-failure`: decision 1, so a source key that is invalid or does not resolve no longer fails the report; the process and index-format failures stay `EVIDENCE_SOURCE_FAILED`.

1. A `rules` key of a source's index that is not a rule ID or does not resolve counts for no rule, and
   `devkit docs evidence` returns one warning `EVIDENCE_MARKER_INVALID` per key, naming the source, the key and its
   code (`CONTRACT_MARKER_INVALID` or the shared resolution's code) with the first node carrying it as `[TARGET]`, and
   still produces the report. An item of the `invalid` list a source's index may carry is reported the same way. A key
   written with a document alias still counts under its canonical rule ID.
   → CAP-DOCS-contract-evidence (planned) rule "Source key validation" (MUST).
2. A key outside a scoped source's `capabilities` is reported the same way with the code
   `EVIDENCE_SOURCE_OUT_OF_SCOPE` (`PADR-scoped-evidence-sources` clause 3).
   → CAP-DOCS-contract-evidence (planned) rule "Source scope enforcement" (MUST).
3. `devkit docs show` returns no `EVIDENCE_MARKER_INVALID` for a source key, as for a pytest argument (the warning
   validation decision of `SPEC-opt-in-contract-evidence`): a dropped key adds nothing to its lookup.
4. `EVIDENCE_SOURCE_FAILED` keeps only the broken process and index cases (`PADR-unavailable-evidence-source`
   clause 2).

## 5. Consequences

- Good: a renamed rule with a stale frontend tag no longer blocks local reports; the warning names the tag to fix.
- Good: `spec-sync`, `reconcile-reviewer` and other consumers meet one code for an invalid link.
- Bad: a stale tag passes every non-strict report; the CI `viewer` job's `--strict` step
  (`PADR-opt-in-vitest-contract-tags`) is where it fails, nightly and on release.
- Bad: if `SPEC-opt-in-contract-evidence` is rejected or drops `EVIDENCE_MARKER_INVALID`, this decision has no code to
  reuse and returns to Planning.

## 6. Confirmation

The restating rules named in Decision Outcome; integration tests of the evidence feature with a fake source writing
a malformed key, an unresolved key and an out-of-scope key, each dropped with one warning while the report exits `0`
(`1` under `--strict`).
