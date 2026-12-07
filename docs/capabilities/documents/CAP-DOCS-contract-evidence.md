---
id: CAP-DOCS-contract-evidence
title: Contract Markers, Rule Evidence and Rule Status
summary: "Defines the contract pytest marker and its devkit-contract plugin, the collected evidence index and its evidence sources, the computed rule status with its review value, devkit docs evidence, which reports and selects rules by counted tests and status, and the rule lookup devkit docs show."
area: documents
status: active
entrypoints:
  - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/
created_at: 2026-12-03
---

# [CAP-DOCS-contract-evidence] Contract Markers, Rule Evidence and Rule Status

## 1. Summary

A test names the capability rules it verifies with the `contract` pytest marker, written with rule IDs
`<CAP ID>#<slug>` (`CAP-DOCS-document-model` section 3.6). The `devkit-contract` plugin that `devkit-docs` ships
validates every marker when pytest collects, in every run of an environment that installs `devkit-docs`, and
writes the collected markers as an index when asked. `devkit docs evidence` builds its report from that index alone,
so the evidence it shows is exactly what collection validated (`ADR-contract-marker-plugin`,
`ADR-collected-rule-evidence`). A rule's status is computed on every call from its in-text marker and its collected
tests, never stored (`ADR-computed-rule-status`): a `[review]`-marked rule without a counted test is `review`, so
`unverified` means only that a test is missing (`ADR-review-rule-status`), and `devkit docs show` assembles one rule's status, the decisions it
cites, its entrypoints, its tests and its text (`ADR-rule-show`). Missing evidence and every status are data: no
check blocks a rule without tests. A suite pytest does not collect counts through evidence sources: commands the
project declares that write the index format, which devkit validates and merges with the pytest collection
(`ADR-external-evidence-sources`); a declared source that cannot run fails the report (`ADR-evidence-source-failure`).

## 2. Scope & Boundary

- **In-Scope**: the marker form, the plugin and its activation, validation at collection, the opt-out, the
  `--contract-index` option and its index, the counting of skipped and expected-to-fail tests, the workspace pytest
  configuration, the declared evidence sources, their validation and merge, `devkit docs evidence` and its
  `--status` selection, the computed rule status with its `review` value and the `RULE_REVIEW_TESTED` notice, and
  the rule lookup `devkit docs show`.
- **Out-of-Scope** (Non-Goals):
  - Rule IDs, their grammar and their resolution: `CAP-DOCS-document-model`; `devkit docs resolve` and `refs`:
    `CAP-DOCS-document-lookup`.
  - Test results, stored reports, per-rule verification commits and a cache of the index. Scope Excluded: the indexes
    exist only as the files one collection writes (the plugin's and each source's).
  - The writer of an evidence source and how its tests name rules: the project that declares it
    (`CAP-VIEW-repository-viewer` section 6.1 for the viewer).
  - The capability's lifecycle `status` (`draft`, `active`, `deprecated`): `CAP-DOCS-document-model`; rule status
    never changes it.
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
7. **Validation with warnings**: [planned: PROP-opt-in-contract-evidence] Replaces **Validation at collection**. WHEN a
   collected item carries a `contract` marker, the plugin MUST validate each argument: one that is missing, a keyword
   argument, not a string or not a rule ID (a document ID without a rule fragment included) is invalid with
   `CONTRACT_MARKER_INVALID`, and one that does not resolve carries the shared resolution's code (`DOCS_ID_UNRESOLVED`
   or `DOCS_ID_DUPLICATE` for its document part, `DOCS_RULE_UNRESOLVED` or `DOCS_RULE_DUPLICATE` for its rule part)
   against the devkit project containing pytest's `rootpath`, found as `devkit docs` commands find it; in a project with
   no capability documents every argument fails with `DOCS_ID_UNRESOLVED`. WHILE strict validation is off and
   `--contract-index` is not given, the plugin MUST issue, in each collecting process (each `pytest-xdist` worker
   included), one pytest warning of category `devkit_docs.adapters.pytest_plugin.ContractMarkerWarning` (a
   `pytest.PytestWarning`) per invalid or unresolved argument on its item, reading `<CODE> <node ID>
   argument=<argument>: <message>` with its fix and the opt-out sentence of **Opt-out**, and MUST drop only that
   argument's link: the item stays collected and runs and its other arguments keep their links.
8. **Escalated warning**: [planned: PROP-opt-in-contract-evidence] IF the project's warning filters (for example
   `filterwarnings = error` or `-W error`) turn a `ContractMarkerWarning` into an error, THEN the plugin MUST catch it
   and report that argument as **Strict validation** does, as a collection error of the item's module, so the session
   never aborts with an internal error.
9. **Project lookup warning**: [planned: PROP-opt-in-contract-evidence] WHILE strict validation is off and
   `--contract-index` is not given, IF the project lookup of **Validation with warnings** fails (for example
   `DEVKIT_ROOT_NESTED`, or no devkit project contains pytest's `rootpath`), THEN the plugin MUST issue one
   `ContractMarkerWarning` per collecting process naming that code, validate no argument and leave every item collected;
   an escalated one is handled as **Escalated warning** states, for each module that carries a marker.
10. **Strict validation**: [planned: PROP-opt-in-contract-evidence] WHERE `--contract-strict` is given or the boolean
    ini option `contract_strict` is true, the plugin MUST fail collection on every invalid or unresolved argument and on
    a failing project lookup of **Validation with warnings**, as a collection error of the item's module naming the
    code, the node ID and the argument in the form of 4.1; the run exits non-zero and the module's tests do not run
    (serially no test runs; under `pytest-xdist` other modules may still run). IF `--contract-index` is given and the
    project lookup fails, THEN the plugin MUST fail collection the same way whatever the strict setting.

### 3.2 Collected index

1. **Collected index**: WHEN pytest runs with `--collect-only --contract-index PATH`, the plugin MUST write one JSON
   object to `PATH` after the collection: the number of collected items and, per canonical rule ID, the collected
   node IDs with their counting fields (4.5). Only this option writes it; nothing stores it.
2. **Index needs collect-only**: IF `--contract-index` is given without `--collect-only`, THEN pytest MUST stop with
   a usage error (exit `4`) and write no file.
3. **Counted tests**: a collected marker test MUST count as evidence unless it carries a `skip` mark or an `xfail`
   mark with no condition argument, judged by the mark's form, never by an evaluated condition; every `skipif` and
   every conditional `xfail` counts and is reported `conditional`. Excluded tests stay in the index with `reason`
   `skip` or `xfail`. No test result is read. A skip called inside a test body is invisible to collection, and the
   test counts.
4. **Invalid arguments in the index**: [planned: PROP-opt-in-contract-evidence] WHILE strict validation is off, WHEN the
   plugin writes the `--contract-index` object, it MUST issue no `ContractMarkerWarning` and MUST carry `invalid`: one
   item per invalid or unresolved argument of **Validation with warnings**, with `node`, `argument`, `code` and
   `message`, in collection order (an empty list when there is none), while `rules` lists every other argument's link, a
   valid argument of the same marker included.

### 3.3 `devkit docs evidence [ID]...`

1. **Evidence report**: `devkit docs evidence` MUST obtain its evidence only from one collection: first the run of
   `python -m pytest --collect-only -q --contract-index <temporary file>` with its own interpreter from the workspace
   root under the project's pytest configuration, deleting the temporary file before exiting, then every evidence
   source the project declares (3.7); it MUST report the merged index. pytest exit `0` or `5` (no tests collected)
   continues the collection; any other exit, or an unreadable index, is `EVIDENCE_COLLECTION_FAILED` carrying the last
   40 lines of the collection output. The report reads the working tree, uncommitted edits included, and `head` names
   the workspace's HEAD commit.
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
6. **Status in the report**: each reported rule MUST carry its status (3.4), `marker` and `work`, and the summary
   MUST count the whole selection per status. `covered`, `uncovered` and `--uncovered` keep their counted-test
   meaning, independent of status: a planned rule without tests is both `planned` and uncovered.
   `devkit docs evidence --area <text> --limit 0 --format json` is the per-area status report; it is never stored.
7. **Area without a match**: IF `--area` is given and no capability of the selection before it (rule 4) has an
   `area` containing the text, THEN the command MUST return the notice `EVIDENCE_AREA_NO_MATCH`, whose message
   names the text and whose `[FIX]` names the distinct non-empty areas of that selection, sorted; it MUST still
   produce the empty report and exit `0`, `--strict` included (`ARCH-08-1-agent-output` section 6). The match stays
   the one of rule 4: a capability ID area prefix such as `WT` is not matched.
8. **Area summary**: [planned: PROP-opt-in-contract-evidence] WHEN the report is produced, `devkit docs evidence` MUST
   count the computed statuses (3.4) of the whole selection after filtering and before paging per capability `area`,
   printing one `[EVIDENCE_AREA: ...]` line per distinct area right before `[EVIDENCE_SUMMARY: ...]` and the same counts
   as the JSON list `summary.areas`, both sorted by area with an empty area first, written `-` in text and `""` in JSON;
   an empty selection prints no area line and an empty list.
9. **Invalid marker notice**: [planned: PROP-opt-in-contract-evidence] WHEN the pytest index of a `devkit docs evidence`
   call lists `invalid` items (**Invalid arguments in the index**), the command MUST return one warning
   `EVIDENCE_MARKER_INVALID` per item, in index order and whatever the selection, whose message names the argument and
   its code and whose `[TARGET]` is the node ID, and MUST still produce the report without those links.
10. **Scoped evidence report**: [planned: PROP-external-evidence-source-scoping] Replaces **Evidence report**.
    `devkit docs evidence` MUST obtain its evidence only from one collection: first the run of
    `python -m pytest --collect-only -q --contract-index <temporary file>` with its own interpreter from the workspace
    root under the project's pytest configuration, deleting the temporary file before exiting, then the evidence
    sources 3.7 rule 8 runs for its selection; it MUST report the merged index. pytest exit `0` or `5` (no tests
    collected) continues the collection; any other exit, or an unreadable index, is `EVIDENCE_COLLECTION_FAILED`
    carrying the last 40 lines of the collection output. The report reads the working tree, uncommitted edits
    included, and `head` names the workspace's HEAD commit.
11. **Status in the report without work**: [planned: PROP-decouple-planned-rule-markers] Replaces **Status in the report**. Each reported rule MUST
    carry its status (3.4) and `marker`, and no work ID, and the summary MUST count the whole selection per status.
    `covered`, `uncovered` and `--uncovered` keep their counted-test meaning, independent of status: a planned rule
    without tests is both `planned` and uncovered. `devkit docs evidence --area <text> --limit 0 --format json` is the
    per-area status report; it is never stored (`PADR-bare-planned-markers`).

### 3.4 Rule status

1. **Computed status**: a rule's status MUST be `planned` when its rule record's `marker` is `planned` (a malformed
   marker included, `CAP-DOCS-document-model` section 3.6), otherwise `partial` when the marker is `partial`,
   otherwise `implemented` when at least one collected test of the rule counts (3.2 rule 3), otherwise `review` when
   the marker is `review` (a malformed one included), otherwise `unverified`. `unverified` therefore means only that a
   test is missing; the counts stay beside the status, so a `planned`, `partial` or `review`-marked rule with tests
   remains visible (`ADR-computed-rule-status`, `ADR-review-rule-status`).
2. **Tested review marker**: WHEN `devkit docs evidence` or `devkit docs show` computes `implemented` for a rule whose
   marker is `review`, it MUST return one notice `RULE_REVIEW_TESTED` per such rule of its selection after filtering
   and before paging, naming the rule ID, with `[TARGET]` the rule's `<path>:<line>` and a `[FIX]` that removes the
   `[review]` marker; the notice never changes the exit, `--strict` included (`ARCH-08-1-agent-output` section 6).
3. **Review in reports**: `devkit docs evidence` and `devkit docs show` MUST report the marker `review` as
   `marker=review` in text and `"review"` in JSON, `devkit docs evidence` MUST count it as `review=<n>` after
   `partial=` in `[EVIDENCE_SUMMARY: ...]` and as `"review"` in the JSON `statuses`, and the five status counts add up
   to `rules`. Without a collection a `review`-marked rule shows no status, as an unmarked one does (3.5 rule 3),
   because a counted test would make it `implemented`.
4. **Status selection**: `devkit docs evidence` MUST accept a repeatable `--status STATUS` naming `implemented`,
   `unverified`, `planned`, `partial` or `review`, keep only the rules whose computed status is one of them, and apply
   it with `--area` and `--uncovered` before paging, so the summary, `[PAGE: ...]` and `total` count what it keeps;
   any other value is `ARGUMENT_INVALID` before any collection runs. The evidence report with `--status unverified` is
   the list of rules that lack a test they should have.
5. **Status is data**: WHEN a report or lookup is produced, the command MUST exit `0` whatever the statuses.
6. **No stored status**: the status MUST be computed on every call from one collection run; no status field, report
   file or cache of the collection is kept after the command exits.
7. **Marker review**: [review] WHEN a change adds or moves a `contract` marker, its reviewer MUST compare the test's
   assertions with the cited rule's text and report a finding when the test verifies only part of the rule without
   stating the uncovered part, or a different behavior; `implemented` records only that a counted test names the
   rule, not that the test verifies all of it.
8. **Link-presence status**: [planned: PROP-opt-in-contract-evidence] Replaces **Computed status**. A rule's status MUST
   be `planned` when its rule record's `marker` is `planned` (a malformed marker included, `CAP-DOCS-document-model`
   section 3.6), otherwise `partial` when the marker is `partial`, otherwise `linked` when at least one collected test
   of the rule counts (3.2 rule 3, 3.7 rule 3), otherwise `unlinked`. `linked` records only that a counted test names
   the rule, never that the test ran or verifies all of it; neither `linked` nor `unlinked` is shown without a
   collection of every source, and the counts stay beside the status, so a `planned` or `partial` rule with tests
   remains visible.
9. **Status selection by link**: [planned: PROP-opt-in-contract-evidence] Replaces **Status selection**. `devkit docs
   evidence` MUST accept a repeatable `--status STATUS` naming `linked`, `unlinked`, `planned` or `partial`, keep only
   the rules whose computed status is one of them, and apply it with `--area` and `--uncovered` before paging, so the
   summary, the area lines, `[PAGE: ...]` and `total` count what it keeps; any other value is `ARGUMENT_INVALID` before
   any collection runs, and for `implemented`, `unverified` or `review` its `[FIX]` names `linked`, `unlinked` or that
   `review` is retired.
10. **Planned capability**: [planned: SPEC-living-spec-status-unification] WHILE a capability's frontmatter `status`
    is `planned`, `devkit docs evidence` and `devkit docs show` MUST give each of its rules, whatever its marker and
    counted tests, the status a `planned` marker gives (rule 1), and MUST report its `marker` as written; its test
    counts stay beside the status (`CAP-DOCS-document-model` section 3.1).
11. **Planned rule with a counted test**: [planned: PROP-decouple-planned-rule-markers] WHEN `devkit docs evidence` or `devkit docs show` reports
    a rule whose marker is `planned` (a malformed one included) and at least one collected test of the rule counts
    (3.2 rule 3), it MUST return one notice `RULE_PLANNED_LINKED` per such rule of its selection after filtering and
    before paging, naming the rule ID, with `[TARGET]` the rule's `<path>:<line>` and a `[FIX]` that removes the
    `[planned]` marker when the behavior is built and otherwise removes the test's link to the rule; the status stays
    `planned`, and the notice never changes the exit, `--strict` included (`ARCH-08-1-agent-output` section 6,
    `PADR-bare-planned-markers`).

### 3.5 `devkit docs show <CAP ID>#<slug>...`

1. **Rule arguments only**: every argument MUST be a rule ID resolved through the shared rule resolution. All
   arguments MUST be resolved before any collection runs, and every failing argument MUST be reported (the
   resolution's code, or `ARGUMENT_INVALID` for a capability ID or another document ID) before the command exits `2`
   without collecting. Repeated arguments naming the same rule are shown once, in first-argument order, with the
   first argument's alias.
2. **One collection per call**: the command MUST run exactly one collection (3.3 rules 1 to 3) shared by every
   argument.
3. **Lookup without collection**: IF the collection fails with `EVIDENCE_COLLECTION_FAILED`,
   `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_SOURCE_FAILED`, THEN the command MUST
   still print the lookup of every rule with the status its `planned` or `partial` marker gives and none otherwise,
   null counts and no tests, and report the warning `RULE_EVIDENCE_UNCOLLECTED` naming the collection's code with
   that code's `[ACTION]`; `implemented` and `unverified` are never shown without a collection of every source.
4. **Decisions cited in the rule**: the lookup MUST list the references inside the rule's extent whose target
   resolves to exactly one document of kind `decision` or `proposal-decision`, once each in first-citation order,
   with that document's status and path; a citation that resolves to nothing is left out without a notice
   (`RULE-document-reference` reports it).
5. **Rule entrypoints**: a rule MAY carry an indented continuation line in its extent starting with `Entrypoints:`
   followed by comma-separated code spans of workspace-relative files (`CAP-TRACE-code-entrypoints`). The lookup
   MUST list those that exist as files with source `rule`, then the capability's frontmatter `entrypoints` with
   source `document`. An item that breaks the path contract, is no code span, names a directory or does not exist
   MUST be left out with the warning `RULE_ENTRYPOINT_INVALID` naming the rule, the line and the item; no check
   blocks on it.
6. **Rule tests**: the lookup MUST list every collected test of the rule with `counted`, `reason`, `conditional` and
   `source`, in the order of 3.7 rule 6, as 3.3 reports them, and no result.
7. **Rule text as written**: the lookup MUST carry the rule's lines from its item line to the end of its extent as
   written, marker included, and its `status`, `marker`, `work` and the status of the document `work` resolves to.
8. **Lookup is data**: WHEN the lookup is produced, a degraded one included, the command MUST exit `0`; warnings
   exit `1` only under `--strict`.
9. **Rule or document arguments**: [planned: PROP-active-work-cli-overlay] Replaces **Rule arguments only**. Every
   argument MUST be a rule ID or the ID or alias of a document of kind `capability`, `usecase`, `ux`,
   `architecture`, `decision`, `design`, `domain` or `operations`, resolved through the shared resolution; all
   arguments MUST be resolved before any collection runs, and every failing argument MUST be reported (the
   resolution's code, or `ARGUMENT_INVALID` for a document of another kind) before the command exits `2` without
   collecting, and repeated arguments naming the same rule or document are shown once, in first-argument order,
   with the first argument's alias.
10. **Collection only for rules**: [planned: PROP-active-work-cli-overlay] Replaces **One collection per call**.
    The command MUST run exactly one collection (3.3 rules 1 to 3) shared by every rule argument, and none when
    every argument names a document.
11. **Document lookup**: [planned: PROP-active-work-cli-overlay] WHEN an argument names a document, the lookup MUST
    carry the document's ID, kind, declared status, path and title and its active-work items
    (`CAP-DOCS-document-lookup` section 3.7), and no rule text, decision, entrypoint or test.
12. **Active work of a rule's capability**: [planned: PROP-active-work-cli-overlay] WHEN an argument names a rule,
    the lookup MUST carry the active-work items of the rule's capability, the same items a document argument naming
    that capability gets, printed once per capability whatever the number of its rules shown.
13. **Active work beside markers**: [planned: PROP-active-work-cli-overlay] the command MUST compute the
    active-work items independently of the rule's in-text marker, so neither changes the other's reported value.
14. **Lookup without a collection**: [planned: PROP-external-evidence-source-scoping] Replaces **Lookup without
    collection**. IF the collection fails with `EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED`,
    `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_SOURCE_FAILED`, THEN the command MUST still print the lookup of
    every rule with the status its `planned` or `partial` marker gives and none otherwise, null counts and no tests, and
    report the warning `RULE_EVIDENCE_UNCOLLECTED` naming the collection's code with that code's `[ACTION]`; a status
    that depends on counted tests is never shown without the pytest collection and every source 3.7 rule 8 runs for
    the arguments, except as 3.7 rule 12 allows for an unavailable source.
15. **Lookup with an unavailable source**: [planned: PROP-external-evidence-source-scoping] IF a source the command
    runs is unavailable (3.7 rule 11) and the rest of the collection succeeds, THEN the command MUST print the lookup
    of every rule with the tests of the pytest collection and of the other sources and the status 3.7 rule 12 gives,
    and return the source's `EVIDENCE_SOURCE_UNAVAILABLE` warning instead of `RULE_EVIDENCE_UNCOLLECTED`.
16. **Rule text and status without work**: [planned: PROP-decouple-planned-rule-markers] Replaces **Rule text as written**. The lookup MUST carry the
    rule's lines from its item line to the end of its extent as written, marker included, and its `status` and
    `marker`, and no work ID or work status (`PADR-bare-planned-markers`).

### 3.6 Workspace configuration

1. **Workspace configuration**: in this repository every `[tool.pytest.ini_options]` MUST add `--strict-markers`
   and none sets `required_plugins`; only `packages/devkit-dist/pyproject.toml` declares the `contract` marker in
   `markers`, so `just test-dist` (no `devkit-docs`) accepts its markers unvalidated while every workspace run,
   `devkit-dist` package runs included, loads the plugin and validates them. A `contract` marker in any other
   configuration's run without the plugin fails collection as an unregistered marker.
   `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`

### 3.7 Evidence sources

An evidence source is a project command that collects tests of a suite pytest does not collect and writes their
rule IDs in the index format of 4.5; devkit validates and merges what it writes (`ADR-external-evidence-sources`,
`ADR-evidence-source-failure`). The writer of a source belongs to the project; the viewer's is in
`CAP-VIEW-repository-viewer` section 6.

1. **Evidence sources**: `[tool.docs.evidence]` of `.devkit/config.toml`
   MAY declare evidence sources as `[[tool.docs.evidence.sources]]` entries with exactly the keys `name` (lower-case
   letters, digits and `-`, unique, never `pytest`), `command` (a non-empty array of strings), and optionally `cwd`
   (an existing workspace-relative directory in canonical form, default the workspace root) and `setup` (one line
   naming how to make the source runnable). IF an entry is malformed, THEN `devkit docs evidence` and
   `devkit docs show` MUST fail with `DOCS_CONFIG_INVALID` naming the value, before any collection runs; the shape of
   the `evidence` table itself belongs to `CAP-DOCS-namespaces` section 3.1.
2. **Source run**: WHEN the pytest run of 3.3 rule 1 has yielded its
   index, the command MUST run each declared source once, in declaration order, as its `command` argument list
   without a shell from its `cwd`, capturing its standard output and error without forwarding them, with
   `DEVKIT_CONTRACT_INDEX` set to the absolute path of a fresh file per source in a temporary directory outside the
   workspace and `DEVKIT_WORKSPACE_ROOT` set to the absolute workspace root, and MUST delete that directory before
   exiting, whatever happened.
3. **Source index**: A source MUST write to `DEVKIT_CONTRACT_INDEX` one
   JSON object of the `--contract-index` format (4.5) whose `rules` keys are the rule IDs as its tests write them
   and whose `collected` counts the tests the source collected; devkit MUST take each test's `node`, `counted`,
   `reason` and `conditional` as written and evaluate no runner mode, and a source test with `counted` true counts
   for 3.4 rule 1 as a counted test of 3.2 rule 3 does.
4. **Source validation**: IF a `rules` key of a source's index is not a
   rule ID or does not resolve, THEN the collection MUST fail with `EVIDENCE_SOURCE_FAILED` whose message names the
   source and lists every failing key with its code (`CONTRACT_MARKER_INVALID`, or the shared resolution's code of
   3.1 rule 4) and the first node carrying it. A key written with a document alias MUST count under its canonical
   rule ID (3.1 rule 5), and a test listed under two keys of one rule MUST count once.
5. **Source failure**: IF a source's command cannot start, exits other
   than `0`, or leaves at `DEVKIT_CONTRACT_INDEX` no file or one that is not a valid object of the 4.5 format, THEN
   `devkit docs evidence` MUST fail with `EVIDENCE_SOURCE_FAILED` (exit `2`) naming the source and carrying the last
   40 lines of its output, with the source's `setup` as `[FIX]` when it is declared, and MUST NOT report without the
   source.
6. **Source in the report**: Every reported test MUST name its source,
   `pytest` for the run of 3.3 rule 1 and the source's `name` otherwise, as `source=<name>` in
   `[EVIDENCE_TEST: ...]` and as `"source"` in each `tests` item of the `evidence` and `show` JSON; a rule's tests
   MUST be listed with the pytest tests first in collection order, then each source's in declaration order of the
   sources and sorted by node within a source, and `collected` MUST be the sum of the items every source collected.
7. **Evidence sources with scope**: [planned: PROP-external-evidence-source-scoping] Replaces **Evidence sources**.
   `[tool.docs.evidence]` of `.devkit/config.toml` MAY declare evidence sources as `[[tool.docs.evidence.sources]]`
   entries with exactly the keys `name` (lower-case letters, digits and `-`, unique, never `pytest`), `command` (a
   non-empty array of strings), and optionally `cwd` (an existing workspace-relative directory in canonical form,
   default the workspace root), `setup` (one line naming how to make the source runnable) and `capabilities` (a
   non-empty array of unique capability IDs, each resolving through the shared resolution to one capability document,
   an alias counting as its canonical ID). IF an entry is malformed, an ID of `capabilities` included, THEN
   `devkit docs evidence` and `devkit docs show` MUST fail with `DOCS_CONFIG_INVALID` naming the value, before any
   collection runs; the shape of the `evidence` table itself belongs to `CAP-DOCS-namespaces` section 3.1.
8. **Scoped source run**: [planned: PROP-external-evidence-source-scoping] Replaces **Source run**. WHEN the pytest
   run of 3.3 rule 10 has yielded its index, the command MUST run once, in declaration order, each declared source
   that has no `capabilities` or whose `capabilities` hold a capability of the command's selection, and no other
   source: for `devkit docs evidence` the capabilities of the rules 3.3 rule 4 selects after `--area`, before
   `--uncovered` and `--status`; for `devkit docs show` the capabilities of its rule arguments. It MUST run each as its
   `command` argument list without a shell from its `cwd`, capturing its standard output and error without forwarding
   them, with `DEVKIT_CONTRACT_INDEX` set to the absolute path of a fresh file per source in a temporary directory
   outside the workspace and `DEVKIT_WORKSPACE_ROOT` set to the absolute workspace root, and MUST delete that
   directory before exiting, whatever happened.
9. **Source scope enforcement**: [planned: PROP-external-evidence-source-scoping] IF a source that declares
   `capabilities` writes a `rules` key whose canonical rule belongs to a capability outside them, THEN that key MUST
   NOT count for any rule, and the command MUST report it as rule 14 reports an invalid key, with the code
   `EVIDENCE_SOURCE_OUT_OF_SCOPE`, so a source skipped by rule 8 can never have held evidence of a selected rule.
10. **Broken source failure**: [planned: PROP-external-evidence-source-scoping] Replaces **Source failure**. IF a
    source's command cannot start while it is not unavailable (rule 11), exits other than `0` and `69`, or exits `0`
    and leaves at `DEVKIT_CONTRACT_INDEX` no file or one that is not a valid object of the 4.5 format, THEN
    `devkit docs evidence` MUST fail with `EVIDENCE_SOURCE_FAILED` (exit `2`) naming the source and carrying the last
    40 lines of its output (or the start error), with the source's `setup` as `[FIX]` when it is declared, and MUST
    NOT report without the source.
11. **Unavailable source**: [planned: PROP-external-evidence-source-scoping] IF a source's command exits `69`, or its
    first element contains no `/` and names no executable found on `PATH`, THEN the source is unavailable: the command
    MUST ignore any index it wrote, continue the collection without its tests and return one warning
    `EVIDENCE_SOURCE_UNAVAILABLE` per unavailable source, whose message names the source and its `capabilities` (or
    every capability) and carries the last 40 lines of its output, with the source's `setup` as `[FIX]` when it is
    declared; the report exits `0`, `1` under `--strict`.
12. **Status without a source**: [planned: PROP-external-evidence-source-scoping] WHEN a source is unavailable, a
    selected rule of a capability in its `capabilities` (any rule when it declares none) MUST keep its computed status
    only when it has a counted test or a `planned` or `partial` marker, and MUST otherwise have no status instead of
    the status 3.4 rule 1 gives: `status=-` in text and `null` in JSON, matched by no `--status` value. Such a rule is
    uncollected; 3.3 rule 6's per-status count does not include it.
13. **Uncollected in the summary**: [planned: PROP-external-evidence-source-scoping] `devkit docs evidence` MUST
    always report `uncollected=<n>` after the status counts in `[EVIDENCE_SUMMARY: ...]` and `"uncollected"` in the
    JSON `summary`, `0` when no source is unavailable, so the status counts and `uncollected` add up to `rules`; an
    uncollected rule counts as neither `covered` nor `uncovered`, and `--uncovered` does not keep it.
14. **Source key validation**: [planned: PROP-external-evidence-source-scoping] Replaces **Source validation**. IF a
    `rules` key of a source's index is not a rule ID or does not resolve, THEN that key MUST NOT count for any rule,
    and `devkit docs evidence` MUST return one warning `EVIDENCE_MARKER_INVALID` (the invalid-link warning of
    `PROP-opt-in-contract-evidence`) per such key, whose message names the source, the key and its code
    (`CONTRACT_MARKER_INVALID`, or the shared resolution's code of 3.1 rule 4) and whose `[TARGET]` is the first node
    carrying it, and MUST still produce the report; it MUST report an item of the `invalid` list a source's index may
    carry (that proposal's index format) the same way, and never fail with `EVIDENCE_SOURCE_FAILED` for a key.
    `devkit docs show` returns no such warning. A key written with a document alias MUST count under its canonical
    rule ID (3.1 rule 5), and a test listed under two keys of one rule MUST count once.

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

### 4.2 Commands

```text
devkit docs evidence [ID]... [-a/--area TEXT] [--uncovered] [--status STATUS]... [-n/--limit N] [--offset N] [-w ROOT]
    [--format text|json] [-q] [-v] [--strict]
devkit docs show <CAP ID>#<slug>... [-w ROOT] [--format text|json] [-q] [-v] [--strict]
```

`--limit` defaults to `20` (`0` for all). The project's pytest configuration selects the test paths; they are not
an option.

### 4.3 Text output of `evidence`

```text
[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n> status=<status> marker=planned|partial|review|- work=<ID|->]
[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no source=<name>]
[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> implemented=<n> unverified=<n> planned=<n> partial=<n> review=<n> collected=<n> head=<commit>]
[PAGE: total=<n> offset=<n> limit=<n> count=<n> next=<n|->]
[NEXT_CMD: uv run devkit docs evidence ... --offset <n>]
```

One `[RULE_EVIDENCE: ...]` line per rule of the page; `[EVIDENCE_TEST: ...]` lines follow only a rule an `ID`
argument named; `source` is `pytest` or the name of the evidence source that collected the test (3.7 rule 6).
`[EVIDENCE_SUMMARY: ...]` covers the whole selection: `covered` rules have at least one counted
test, the five status counts add up to `rules`, `collected` is the number of items every source gathered and
`head` the workspace commit (`-` outside Git).
`[PAGE: ...]` and `[NEXT_CMD: ...]` follow `ARCH-08-1-agent-output` section 3; an empty selection still prints the
summary with `rules=0` and `[PAGE: ...]` with `count=0`.

### 4.4 Text output of `show`

```text
[RULE_STATUS: <rule ID> status=<status|-> marker=planned|partial|review|- work=<ID|-> work_status=<status|-> counted=<n|-> excluded=<n|-> conditional=<n|-> document=<CAP ID> document_status=<status> path=<path> line=<n> name="<name>"]
[RULE_DECISION: <rule ID> decision=<ID> status=<status> path=<path>]
[RULE_ENTRYPOINT: <rule ID> path=<path> source=rule|document]
[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no source=<name>]
[RULE_SHOW: rules=<n> collected=<n|-> head=<commit|->]
[RULE_TEXT: <rule ID> lines=<n>]
<the n lines of the rule as written>
```

First the result lines of every rule in argument order, then `[RULE_SHOW: ...]`, then one `[RULE_TEXT: ...]` block
per rule; only those blocks, last in the output, hold raw lines. `[RULE_STATUS: ...]` appends `alias=<alias>` when
the argument used one, as `[CAP_RULE: ...]` does; a kind with no item prints no line. Without a collection the
counts and `collected` are `-` and no `[EVIDENCE_TEST: ...]` line is printed.

### 4.5 JSON and index

`evidence --format json` prints one object:
`{"head", "summary": {"rules", "covered", "uncovered", "collected", "statuses": {"implemented", "unverified",
"planned", "partial", "review"}}, "rules": [{"id", "document", "status", "marker", "work", "tests": [{"node", "counted",
"reason", "conditional", "source"}]}], "total", "offset", "limit", "next", "notices"}`; `tests` is always present.

`show --format json` prints one object `{"head", "collected", "rules": [{"id", "document", "slug", "name", "path",
"line", "document_status", "alias", "status", "marker", "work", "work_status", "counted", "excluded",
"conditional", "decisions": [{"id", "status", "path"}], "entrypoints": [{"path", "source"}], "tests": [{"node",
"counted", "reason", "conditional", "source"}], "text"}], "notices"}`; list keys are always present and absent scalars are
`null`. On argument errors it prints `{"errors", "notices"}` instead.

The `--contract-index` file is one object `{"version": 1, "collected": <n>, "rules": {"<rule ID>": [{"node",
"counted", "reason", "conditional"}]}}`, rules under their canonical IDs and tests in collection order;
`devkit_docs.features.evidence.usecases.collect` returns the merged index to later reports. An evidence source writes
the same object with its rule IDs as its tests write them (3.7 rule 3); the `source` of a report item is never in an
index.

This repository declares the viewer's Vitest suite as a source:

```toml
[[tool.docs.evidence.sources]]
name = "viewer"
command = ["bash", "scripts/viewer.sh", "contract-index"]
setup = "just viewer install"
```

### 4.6 Exit codes

`0` when the report or lookup is produced, uncovered rules, every status and a lookup without collection (any
failure 3.5 rule 3 names, `EVIDENCE_SOURCE_FAILED` included) included;
`2` on any error code below. Warnings exit `0` (`1` under `--strict`); the notices `EVIDENCE_AREA_NO_MATCH` and
`RULE_REVIEW_TESTED` never change the exit. A pytest run with an invalid marker exits non-zero (`2` serially, as any collection error).

### 4.7 Error codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `CONTRACT_MARKER_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.ContractMarkerInvalidError` | Collection: a `contract` marker with no argument, a keyword argument, a non-string argument or an argument that is not a rule ID (3.1 rule 4). |
| `EVIDENCE_COLLECTION_FAILED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionFailedError` | `evidence` (for `show`, the cause `RULE_EVIDENCE_UNCOLLECTED` names): pytest exited other than `0` or `5`, or wrote no readable index; the message carries the bounded output, including any `CONTRACT_MARKER_INVALID` or `DOCS_*` lines. |
| `EVIDENCE_PLUGIN_DISABLED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidencePluginDisabledError` | `evidence` (for `show`, a cause): the project runs pytest with `-p no:devkit-contract` or autoload off; `[ACTION]` says the project opted out of contract evidence and that removing the opt-out collects it. |
| `EVIDENCE_SOURCE_FAILED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceSourceFailedError` | `evidence` (for `show`, a cause): a declared source could not start, exited other than `0`, wrote no valid index, or wrote rule IDs that are invalid or unresolved (each key listed with its `CONTRACT_MARKER_INVALID` or `DOCS_*` code and first node); the message names the source and carries the last 40 lines of its output; `[FIX]` is the source's `setup` when declared (3.7 rules 4 and 5). |
| `EVIDENCE_COLLECTION_UNAVAILABLE` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionUnavailableError` | `evidence` (for `show`, a cause): pytest cannot be imported by the interpreter running devkit; `[ACTION]` names `uv run devkit docs evidence`. |
| `DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE` | `ERROR` | `devkit_docs.base.errors` | Collection: an unresolved marker argument; `evidence` and `show`: an unresolved argument (`CAP-DOCS-document-lookup` 4.5). |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | `evidence`: a negative `--limit` or `--offset`, an `ID` naming a document that is not a capability, or an unknown `--status` value (3.4 rule 4), before any collection; `show`: an argument that is not a rule ID. |
| `RULE_EVIDENCE_UNCOLLECTED` | `WARNING` | `devkit_docs.features.evidence.models.errors.RuleEvidenceUncollectedWarning` | `show`: the collection failed with the code the message names; the lookup was printed without tests (3.5 rule 3), for example after `EVIDENCE_SOURCE_FAILED`; `[ACTION]` is that code's. |
| `RULE_ENTRYPOINT_INVALID` | `WARNING` | `devkit_docs.features.evidence.models.errors.RuleEntrypointInvalidWarning` | `show`: an `Entrypoints:` item left out (3.5 rule 5); `[TARGET]` is `<path>:<line>`. |
| `EVIDENCE_AREA_NO_MATCH` | `NOTICE` | `devkit_docs.features.evidence.models.errors.EvidenceAreaNoMatchNotice` | `evidence`: `--area` keeps no capability of the selection (3.3 rule 7); `[TARGET]` is `--area` and `[FIX]` names the selection's areas. |
| `RULE_REVIEW_TESTED` | `NOTICE` | `devkit_docs.features.evidence.models.errors.RuleReviewTestedNotice` | `evidence` and `show`: a `review`-marked rule computed `implemented` (3.4 rule 2); `[TARGET]` is `<path>:<line>` and `[FIX]` removes the marker. |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `evidence` and `show`: a malformed `[[tool.docs.evidence.sources]]` entry, before any collection (3.7 rule 1); the `[tool.docs]` shape itself: `CAP-DOCS-namespaces`. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `devkit_docs.base.errors.DocumentInvalidWarning` | `evidence` and `show`: a file the index left out. |

## 5. Example

A workspace with capability CAP-A-x (rules First, Second and Third, Third marked `[review]`) and these tests:

```python
@pytest.mark.contract("CAP-A-x#first")
def test_one(): ...

@pytest.mark.xfail(reason="not yet")
@pytest.mark.contract("CAP-A-x#first")
def test_two(): ...
```

`uv run devkit docs evidence CAP-A-x` prints (the `[EVIDENCE_TEST: ...]` lines of a rule follow only when its rule ID is
the argument, as in the source example below):

```text
[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=implemented marker=- work=-]
[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unverified marker=- work=-]
[RULE_EVIDENCE: CAP-A-x#third counted=0 excluded=0 conditional=0 status=review marker=review work=-]
[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 implemented=1 unverified=1 planned=0 partial=0 review=1 collected=2 head=0308f4ab4c2e...]
[PAGE: total=3 offset=0 limit=20 count=3 next=-]
```

and `--format json` prints the same report as
`{"head": "0308f4ab4c2e...", "summary": {"rules": 3, "covered": 1, "uncovered": 2, "collected": 2, "statuses":
{"implemented": 1, "unverified": 1, "planned": 0, "partial": 0, "review": 1}}, "rules": [{"id": "CAP-A-x#first", "document":
"CAP-A-x", "status": "implemented", "marker": null, "work": null, "tests": [{"node": "tests/test_a.py::test_one",
"counted": true, "reason": null, "conditional": false}, {"node": "tests/test_a.py::test_two", "counted": false,
"reason": "xfail", "conditional": false}]}, {"id": "CAP-A-x#second", "document": "CAP-A-x", "status": "unverified",
"marker": null, "work": null, "tests": []}, {"id": "CAP-A-x#third", "document": "CAP-A-x", "status": "review",
"marker": "review", "work": null, "tests": []}], "total": 3, "offset": 0, "limit": 20, "next": null, "notices": []}`.

`uv run devkit docs show CAP-A-x#first` prints, when rule First cites ADR-a and the capability declares the
entrypoint `src/x.py`:

```text
[RULE_STATUS: CAP-A-x#first status=implemented marker=- work=- work_status=- counted=1 excluded=1 conditional=0 document=CAP-A-x document_status=active path=docs/capabilities/a/CAP-A-x.md line=12 name=First]
[RULE_DECISION: CAP-A-x#first decision=ADR-a status=accepted path=docs/decisions/ADR-a.md]
[RULE_ENTRYPOINT: CAP-A-x#first path=src/x.py source=document]
[EVIDENCE_TEST: tests/test_a.py::test_one rule=CAP-A-x#first counted=yes reason=- conditional=no source=pytest]
[EVIDENCE_TEST: tests/test_a.py::test_two rule=CAP-A-x#first counted=no reason=xfail conditional=no source=pytest]
[RULE_SHOW: rules=1 collected=2 head=0308f4ab4c2e...]
[RULE_TEXT: CAP-A-x#first lines=1]
1. **First**: the first rule (ADR-a).
```

With a declared source `web` whose index lists `web/a.test.ts::renders` under the alias key CAP-A-old#second,
`uv run devkit docs evidence CAP-A-x#second` prints:

```text
[RULE_EVIDENCE: CAP-A-x#second counted=1 excluded=0 conditional=0 status=implemented marker=- work=-]
[EVIDENCE_TEST: web/a.test.ts::renders rule=CAP-A-x#second counted=yes reason=- conditional=no source=web]
[EVIDENCE_SUMMARY: rules=1 covered=1 uncovered=0 implemented=1 unverified=0 planned=0 partial=0 review=0 collected=3 head=0308f4ab4c2e...]
[PAGE: total=1 offset=0 limit=20 count=1 next=-]
```
