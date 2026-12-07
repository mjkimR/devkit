---
id: PADR-warning-contract-validation
title: Contract marker validation warns unless strict
summary: For contract markers that must never block a test run, we keep the devkit-contract plugin autoloaded and report invalid markers as pytest warnings and index entries unless strict validation is requested, accepting that a stale marker no longer fails a run by default.
proposal: PROP-opt-in-contract-evidence
supersedes: [ADR-contract-marker-plugin, ADR-collected-rule-evidence, ADR-capability-rule-ids]
status: draft
created_at: 2026-12-07
---

# [PADR-warning-contract-validation] Contract marker validation warns unless strict

## 1. Context & Problem Statement

`ADR-contract-marker-plugin` makes the autoloaded `devkit-contract` plugin fail collection of a module whose
`contract` marker has an invalid or unresolved argument, in every run of an environment that installs `devkit-docs`,
consumer projects included. A rule rename in a documentation change therefore stops unrelated test runs at collection,
in `build-verify` worktrees and in consumer suites, and `devkit docs evidence`, which runs the same collection, fails
entirely with `EVIDENCE_COLLECTION_FAILED` on one stale marker (`envelopes/scout-01.yaml`). The plugin must stay
autoloaded: twelve package pytest configurations add `--strict-markers` and only `packages/devkit-dist/pyproject.toml`
declares the marker, so the plugin's registration is what lets every other package run accept it, and those package
files are outside this change.

## 2. Decision Drivers

- No `contract` marker problem fails a test run or the evidence report unless someone asked for strict checking.
- A stale or malformed marker stays visible where it is written and in the evidence report.
- Marker registration keeps working in every workspace and consumer run under `--strict-markers` without editing any
  package configuration.
- A suite without markers stays unaffected, outside a devkit project included.

## 3. Considered Options

- A. Warn by default, strict on request (selected, the repository's own opt-in pending the user): each invalid
  argument is a pytest warning and its link is dropped; `--contract-strict` or the ini option `contract_strict`
  restores the collection error.
- B. No validation by default: registration only, validation under strict or `--contract-index`; a stale marker is
  silent in test runs.
- C. Keep blocking in this repository through configuration, warn only elsewhere: keeps the in-repository friction, and
  a root-configuration opt-in covers root runs only, since package-directory runs read package files this change does
  not own.
- Keep the current state: rejected by the proposal's direction.

For the evidence report: (E1) `--contract-index` implies strict, so one stale marker still hides every rule's
evidence; (E2) the index lists invalid arguments and the report warns about each (selected).

## 4. Decision Outcome

Chosen (pending `plan-accept`): A with E2, because it never blocks (first driver) while keeping the problem visible in
every run and report (second driver), and needs no configuration change (third driver).

1. **Registration**: the plugin stays registered under `pytest11` as `devkit-contract` and active in every run that
   loads it; it registers the `contract` marker, `--contract-index`, `--contract-strict` and the boolean ini option
   `contract_strict`, and loads the project only when a collected item carries the marker.
2. **Warning by default**: the argument forms, resolution codes and project of `ADR-contract-marker-plugin` clause 5
   stay. While strict validation is off and no index is requested, each invalid or unresolved argument is one pytest
   warning of category `ContractMarkerWarning` (a `pytest.PytestWarning`) on its item per collecting process, naming
   the code, node ID, argument and the opt-out; only that argument's link is dropped and the item still runs.
   → CAP-DOCS-contract-evidence (planned) rule "Validation with warnings" (MUST).
3. **Escalated warning**: when the project's warning filters (`filterwarnings = error`, `-W error`) turn that warning
   into an error, the plugin catches it and reports the argument as a strict collection error of its module, since an
   uncaught exception in the collection hook aborts the whole session with an internal error (exit `3`),
   `devkit docs evidence` included. → CAP-DOCS-contract-evidence (planned) rule "Escalated warning" (MUST).
4. **Project lookup**: while strict validation is off and no index is requested, a failing project lookup is one
   warning per collecting process naming its code, and no argument is validated. → CAP-DOCS-contract-evidence (planned) rule
   "Project lookup warning" (MUST).
5. **Strict on request**: with `--contract-strict` or `contract_strict = true`, the plugin fails collection with the
   codes and form `ADR-contract-marker-plugin` clauses 4 and 5 define. → CAP-DOCS-contract-evidence (planned) rule
   "Strict validation" (MUST).
6. **Index**: with `--contract-index` and strict validation off, the plugin issues no warning, so no warning filter
   can stop the evidence collection; the `--contract-index` object gains `invalid`, the list of invalid or unresolved arguments with `node`,
   `argument`, `code` and `message`; a valid argument of the same marker keeps its link. → CAP-DOCS-contract-evidence
   (planned) rule "Invalid arguments in the index" (MUST).
7. **Evidence report**: `devkit docs evidence` passes no strict option, reports each invalid argument of the index as
   the warning `EVIDENCE_MARKER_INVALID` and still produces the report. A project that sets `contract_strict = true`
   in its own configuration gets `EVIDENCE_COLLECTION_FAILED` on an invalid marker, as today. → CAP-DOCS-contract-evidence
   (planned) rule "Invalid marker notice" (MUST).
8. **Configuration**: no package `pyproject.toml` changes; `packages/devkit-dist/pyproject.toml` keeps declaring the
   marker for runs without `devkit-docs`. This repository adds no strict opt-in unless the user's answer to the
   proposal's question selects one; that opt-in would be the CI `just test` step setting
   `PYTEST_ADDOPTS=--contract-strict` in `.github/workflows/ci.yml` (added to `boundaries.owns`), which reaches root
   and package-directory runs alike; never the `just test-dist` step, whose environment has no plugin to know the
   option. That CI runs only nightly, on manual dispatch and at release, never on push or pull request, so a stale
   marker turns it red only after it lands; before landing the signal stays the warning and `EVIDENCE_MARKER_INVALID`.
   Nested pytest runs of that step (the `devkit rules test` runner passes its environment) inherit the option. A
   root ini `contract_strict = true` is not offered: `devkit docs evidence` runs under the root configuration and
   would fail on one stale marker again (clause 7).
9. **Consumer note**: the upgrade bullets of `guides/INSTALL_GUIDE.md` and the `devkit-docs` README say that an invalid
   marker now warns (a module collection error under `filterwarnings = error`), that `--contract-strict` restores the
   collection error, that a project-owned `contract` marker still needs the opt-out `-p no:devkit-contract`, and that
   managed rule tests run by `devkit rules test` carry devkit's own rule IDs and warn as unresolved in a consumer
   project.

Supersedes in part `ADR-contract-marker-plugin`: Decision Outcome clause 4 and the failure parts of clause 5, which now
hold only under strict validation or when the project's warning filters escalate the warning (Escalated warning), and clause 9, the consumer note. Its registration, activation, lazy loading, opt-out,
configuration and plugin-disabled clauses remain in force.

Supersedes in part `ADR-collected-rule-evidence`: Decision Outcome clause 1, the index contents, which gain `invalid`.
Its collection, counting and canonical-ID clauses remain in force.

Supersedes in part `ADR-capability-rule-ids`: Decision Outcome clause 8, the sentence that the contract marker rejects a
stale test marker; a stale marker now warns, and fails only under strict validation.

## 5. Consequences

- Good: a rename or a typo in a marker never stops `build-verify`, a consumer suite or the evidence report.
- Good: no package configuration changes; `--strict-markers` keeps catching a misspelled marker name.
- Bad: a stale marker passes every run by default; its warning in the pytest summary and the evidence notice are the
  only signals, unless a project opts into strict validation.
- Bad: a project that turns pytest warnings into errors (`-W error`) gets a collection error of the marked module, as
  today, by its own setting; its evidence report is unaffected because index collection issues no warning.
- Neutral: under `pytest-xdist` each worker collects and relays its own warning, so a summary shows one copy per
  worker (`materials/options.md`).
- Risk: `PYTEST_DISABLE_PLUGIN_AUTOLOAD` or the opt-out still drops registration, so a marked module then fails as an
  unregistered marker, as today.
- Follow-up: `PROP-external-evidence-source-scoping` decides whether an evidence source's invalid keys also degrade to
  `EVIDENCE_MARKER_INVALID`; until then they keep failing with `EVIDENCE_SOURCE_FAILED`.

## 6. Confirmation

Integration tests of the plugin (`packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py`): an invalid
and an unresolved argument each warn with exit `0` and the item runs; a valid argument beside an invalid one keeps its
link in the index; `invalid` in the index; strict by option and by ini fails collection as before; a failing project
lookup warns once per collecting process; under `filterwarnings = error` an invalid argument is a collection error
of its module and the session does not abort; `--contract-index` issues no warning under `filterwarnings = error`;
the opt-out. Integration tests of `devkit docs evidence` showing `EVIDENCE_MARKER_INVALID` with exit
`0`, `1` under `--strict`; `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` unchanged.
