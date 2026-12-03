---
id: PROP-contract-test-marker
title: contract pytest marker with collection-time validation and coverage report
summary: Adds a contract pytest marker that every package suite validates at collection against rule IDs, and a coverage report built from the same collected markers, so test evidence links to single rules.
status: reviewing                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [PROP-capability-rule-ids]
boundaries:
  owns:
    - pyproject.toml
    - packages/devkit-advisory/pyproject.toml
    - packages/devkit-cli/pyproject.toml
    - packages/devkit-core/pyproject.toml
    - packages/devkit-dist/pyproject.toml
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-mcp/pyproject.toml
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-viewer/pyproject.toml
    - packages/devkit/pyproject.toml
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - .devkit/architecture.toml
    - docs/capabilities/documents/
    - docs/architecture/ARCH-05-2-components.md
    - docs/steering/glossary.md
    - docs/development/reference/README.md
    - guides/INSTALL_GUIDE.md
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-contract-test-marker] contract pytest marker with collection-time validation and coverage report

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Tests verify capability rules today without saying which rule they verify, so evidence gaps cannot be measured.
Package suites run both from the repository root and from a package directory, and several packages carry their own
pytest `addopts`, so a marker registered in one place may not be validated everywhere.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q2**: Where does the `contract` pytest marker live so every package's suite registers and validates it at collection (root `pyproject.toml`, a shared plugin in `devkit-core` or `devkit-docs`), without adding a forbidden import edge?
- **Q3'**: How do the lookup and the report obtain the collected-marker set (static scan or `pytest --collect-only`) so it matches what collection validates? (Replaces the parent's Q3 on obtaining test results, dropped by the user.) Shared between `PROP-contract-test-marker` and `PROP-rule-status-lookup`; whichever plans first settles it.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`,
   validated at collection: an unknown ID fails collection. A coverage report is generated from the markers.

Scope:

- Register a `contract` marker so every package suite validates it at collection (an unknown rule ID fails), including
  runs from a package directory, and so does every consumer project that installs `devkit-docs` (user).
- The collected marker index is the sole evidence source, built by the same collection that validates the IDs.
- Generate a coverage report from the markers.
- Choose a plugin home without forbidden import edges: `devkit-dist` stays free of `devkit_agt` and the MCP SDK, and
  `devkit-core` imports no application package.
- Skipped and xfail tests: decided in Planning (below).
- The `pyproject.toml` files are owned for their `[tool.pytest]` sections only, plus the `pytest11` entry point in
  `packages/devkit-docs/pyproject.toml`. Development also writes the new capability
  `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, the new feature directory
  `packages/devkit-docs/src/devkit_docs/features/evidence/` and the adapter
  `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`.

### Planning decisions

Target documents: `target-docs.md`. Evidence: `MAT-contract-marker-planning-evidence`.

- **Q2 (plugin home)**, `PADR-contract-marker-plugin`: the plugin is `devkit_docs.adapters.pytest_plugin`, loaded
  through a `pytest11` entry point of `devkit-docs`, so the root run, `just test <module>` and package-directory
  runs all load it without any `conftest.py` or `-p` option. An invalid marker is a collection error of its module
  carrying the code; the run fails, and under `pytest-xdist` other modules may still run. No source import edge is
  added, and `devkit-dist` configuration names no `devkit_docs` module.
- **Consumer activation (q1, user)**: the plugin is always on wherever `devkit-docs` is installed, consumer projects
  included; `-p no:devkit-contract` is the only opt-out. This replaces the `required_plugins` gate of turn 1.
- **No `required_plugins` (host)**: no configuration sets it. Activation no longer needs it, and `--strict-markers`
  in every configuration already fails a `contract` marker in an environment without the plugin, because only
  `devkit-dist` declares the marker in ini. `just test-dist` (no `devkit-docs`) therefore accepts `devkit-dist`
  markers unvalidated, and every workspace run, `devkit-dist` package runs included, validates them. Dropping it
  also removes turn 1's risk that a stale environment stops every `just test` run.
- **Projects without devkit documents (host)**: the plugin loads no project or index until a collected item carries
  the marker, so unmarked suites run unchanged even outside a devkit project or Git work tree. A marked test in a
  project with no capability documents fails collection with `DOCS_ID_UNRESOLVED`, the shared resolution's code (no
  new code); a failing project lookup is a collection error carrying its own code. Each plugin collection error names
  the opt-out as the fix for a project-owned `contract` marker.
- **Consumer migration (host)**: the repository keeps no hand-written changelog. The migration is stated in an
  upgrade bullet of `guides/INSTALL_GUIDE.md`, in the `devkit-docs` README and in the summary of the ADR promoted
  from `PADR-contract-marker-plugin`: a test carrying the project's own `contract` marker now fails collection;
  opt out with `-p no:devkit-contract` and declare the marker in the project's `markers`; sync after upgrading. The
  guide and README text are standing statements with no version reference. The change is breaking for consumers,
  so the release carrying it takes a minor bump (`ARCH-07-deployment` §1), applied at release time, not in
  Development. In an opted-out project `devkit docs evidence` reports `EVIDENCE_PLUGIN_DISABLED`.
- **Q3' (evidence source)**, `PADR-collected-rule-evidence`: settled here for both proposals. The index comes only
  from `pytest --collect-only` with the plugin's `--contract-index PATH`, from one complete collection; there is no
  static scan. `devkit docs evidence` runs that collection from the workspace root with its own interpreter and the
  project's pytest configuration and deletes the temporary index. Full collection costs 1.9-8.4 s here.
  Recommendation for `PROP-rule-status-lookup`: reuse the `devkit_docs.features.evidence` collection use case for
  the lookup and the status report; accept one collection per call or add a cache keyed by the test tree.
- **Skipped and xfail tests**: a collected marker test counts unless it carries `skip` or an `xfail` with no
  condition; every `skipif` and conditional `xfail` counts and is flagged `conditional`; excluded tests stay listed
  with their reason. The judgment uses the mark's form only, because boolean conditions are already evaluated at
  import and would make evidence differ per host. An unconditional `xfail` declares the behavior does not hold, and
  `skip` never runs, so neither may promote a rule to `implemented`.
- **Report surface**: `devkit docs evidence [ID]...` with `--area`, `--uncovered`, paging, `--format text|json`;
  `[RULE_EVIDENCE: ...]`, `[EVIDENCE_TEST: ...]` and `[EVIDENCE_SUMMARY: ...]` lines or one JSON object; exit `0`
  with uncovered rules, `2` on `EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED` or
  `EVIDENCE_COLLECTION_UNAVAILABLE`
  (`target-docs.md` section 1). The name avoids "coverage", which `just test-cov` already uses for code coverage.
- **Marker form**: one or more positional rule IDs; a document ID without a rule fragment, keyword arguments or no
  argument fail collection with `CONTRACT_MARKER_INVALID`; an unresolved argument fails with the shared resolution's `DOCS_ID_*` or `DOCS_RULE_*` code;
  aliases resolve to canonical IDs through `devkit docs resolve`, so either rename policy of
  `PROP-capability-rule-ids` works.
- **Feature home**: a new `devkit_docs.features.evidence` feature with edges to `devkit_docs.features.documents`
  and `devkit_dist.features.project` in `.devkit/architecture.toml`; the pytest adapter sits beside
  `adapters/cli.py` (`ARCH-05-2-components` 1.1).
- **Not taken from challenger-01**: no `test-affected` selection for marked tests after a docs-only rule rename; the
  full CI run, which the user trusts as the gate, catches a stale marker.
- **Size**: M holds: one plugin, one feature with one command, ten one-to-two-line configuration edits, one new
  capability and one upgrade bullet. `dev_effort` stays `medium`.

Sequencing: Depends on `PROP-capability-rule-ids`. Precedes `PROP-rule-status-lookup` and the three backfill proposals.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Marking existing tests with rule IDs (the backfill proposals).
- Computing rule status or the rule lookup (`PROP-rule-status-lookup`).

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept contract-test-marker --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff contract-test-marker`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
