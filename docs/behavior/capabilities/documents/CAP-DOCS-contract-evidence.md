---
id: CAP-DOCS-contract-evidence
title: Contract Markers, Rule Evidence and Rule Status
summary: "Defines the optional contract pytest marker and its warning devkit-contract plugin, the evidence index and its capability-scoped sources, the linked or unlinked rule status, devkit docs evidence, and devkit docs show for rules and documents with their active work."
area: documents
status: active
entrypoints:
  - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
  - packages/devkit-docs/src/devkit_docs/features/evidence/
created_at: 2026-12-03
---

# [CAP-DOCS-contract-evidence] Contract Markers, Rule Evidence and Rule Status

## 1. Summary

A test MAY name the rules it checks with the `contract` pytest marker, written with the IDs `<document ID>#<slug>` of
rules of capability and invariant documents (`CAP-DOCS-document-model` section 3.6); no rule needs one (`ADR-opt-in-contract-links`). The
`devkit-contract` plugin that `devkit-docs` ships validates every marker when pytest collects, in every run of an
environment that installs `devkit-docs`: an invalid or unresolved argument is a pytest warning and its link is
dropped, and only strict validation, on request, fails collection (`ADR-warning-contract-validation`). The plugin
writes the collected markers as an index when asked, with the invalid arguments listed, and `devkit docs evidence`
builds its report from that index alone, warning about each invalid argument (`ADR-contract-marker-plugin`,
`ADR-collected-rule-evidence`). A rule's status is computed on every call from its in-text marker and its collected
tests, never stored (`ADR-computed-rule-status`): `linked` when a counted test names it and `unlinked` otherwise,
which proves a link, never verification. `devkit docs show` assembles one rule's status, cited decisions,
entrypoints, tests and text (`ADR-rule-show`), for a knowledge address the selected Markdown and evidence, and for a Living Spec document ID the active proposals and specs
targeting it and each rule's document (`ADR-active-work-overlay`). Missing evidence and every status are data: no
check blocks a rule without tests. A suite pytest does not collect counts through declared evidence sources, commands
writing the index format that devkit validates and merges with the pytest collection.
A source declaring the capabilities its tests name runs only for a selection holding one.
A source that cannot run on this host is reported unavailable and the rules only it could link have no status, an
invalid key it writes is dropped with a warning, and a broken source fails the report
(`ADR-external-evidence` §4).

Scope: all
Applies: global/intent/test-links

## 2. Scope & Boundary

- **In-Scope**: the marker form, the plugin and its activation, validation at collection with its warnings and the
  strict option, the opt-out, the `--contract-index` option and its index with the `invalid` list, the counting of
  skipped and expected-to-fail tests, the workspace pytest configuration, the declared evidence sources, their
  capability scope, validation, unavailability and merge, `devkit docs evidence` with its `--status` selection, area
  summary and `EVIDENCE_MARKER_INVALID` warning, the computed link-presence rule status, and `devkit docs show` on rule
  and Living Spec document IDs and knowledge addresses with their active work.
- **Out-of-Scope** (Non-Goals):
  - Rule IDs, their grammar and their resolution: `CAP-DOCS-document-model`; `devkit docs resolve` and `refs`:
    `CAP-DOCS-document-lookup`.
  - Test results, stored reports, per-rule verification commits and a cache of the index. Scope Excluded: the indexes
    exist only as the files one collection writes (the plugin's and each source's).
  - The writer of an evidence source and how its tests name rules: the project that declares it
    (`CAP-VIEW-repository-viewer` section 6.1 for the viewer).
  - The document's lifecycle `status` (`planned`, `active`, `retired`): `CAP-DOCS-document-model`; rule status
    never changes it.
  - Code coverage: `just test-cov` (`docs/reference/development/setup.md`).

## 3. Business Rules & Policies

### 3.1 Marker and plugin

1. **Marker form**: a test that names the rules it checks MUST do so with `pytest.mark.contract(...)` holding one or
   more rule IDs as positional strings and no keyword argument. The marker MAY sit on a function, a class, a module
   `pytestmark` or a `pytest.param`; every form counts the same.
2. **Plugin**: `devkit-docs` MUST register the plugin `devkit_docs.adapters.pytest_plugin` under pytest's `pytest11`
   entry-point group as `devkit-contract`, so every pytest run of an environment that installs `devkit-docs` loads
   it.
3. **Activation**: the plugin MUST be active in every pytest run that loads it, consumer projects included, with no
   configuration condition; it registers the `contract` marker, the `--contract-index` and `--contract-strict`
   options and the boolean ini option `contract_strict`. It MUST NOT load the project or its document index until a
   collected item carries the marker, so a suite without markers is unaffected, even outside a devkit project or a
   Git work tree.
4. **Validation at collection**: WHEN a collected item carries a `contract` marker, the plugin MUST validate each
   argument: one that is missing, a keyword argument, not a string or not a rule ID (a document ID without a rule
   fragment included) is invalid with `CONTRACT_MARKER_INVALID`, and one that does not resolve carries the shared
   resolution's code (`DOCS_ID_UNRESOLVED` or `DOCS_ID_DUPLICATE` for its document part, `DOCS_RULE_UNRESOLVED` or
   `DOCS_RULE_DUPLICATE` for its rule part) against the devkit project containing pytest's `rootpath`, found as
   `devkit docs` commands find it; in a project with no document that has rules every argument fails with
   `DOCS_ID_UNRESOLVED`. WHILE strict validation is off and `--contract-index` is not given, the plugin MUST issue,
   in each collecting process (each `pytest-xdist` worker included), one pytest warning of category
   `devkit_docs.adapters.pytest_plugin.ContractMarkerWarning` (a `pytest.PytestWarning`) per invalid or unresolved
   argument on its item, reading `<CODE> <node ID> argument=<argument>: <message>` with its fix and the opt-out
   sentence of **Opt-out**, and MUST drop only that argument's link: the item stays collected and runs and its other
   arguments keep their links.
   `packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py`
5. **Canonical IDs**: an argument written with a document alias MUST resolve to the rule of the current document
   through the same resolution as `devkit docs resolve`, and the index lists it under that canonical ID.
6. **Opt-out**: a project whose tests use `contract` as a marker of its own MUST be able to turn the plugin off with
   `-p no:devkit-contract` in its pytest `addopts` (or by turning plugin autoloading off) and then declares the
   marker in its own `markers`. Every `ContractMarkerWarning` and every collection error the plugin reports MUST name
   this opt-out as the fix for a project-owned `contract` marker.
7. **Escalated warning**: IF the project's warning filters (for example `filterwarnings = error` or `-W error`) turn a
   `ContractMarkerWarning` into an error, THEN the plugin MUST catch it and report that argument as **Strict
   validation** does, as a collection error of the item's module, so the session never aborts with an internal error.
8. **Project lookup warning**: WHILE strict validation is off and `--contract-index` is not given, IF the project
   lookup of **Validation at collection** fails (for example `DEVKIT_ROOT_NESTED`), THEN the plugin MUST issue one
   `ContractMarkerWarning` per collecting process naming that code, validate no argument and leave every item
   collected; an escalated one is handled as **Escalated warning** states, for each module that carries a marker.
9. **Strict validation**: WHERE `--contract-strict` is given or the boolean ini option `contract_strict` is true, the
   plugin MUST fail collection on every invalid or unresolved argument and on a failing project lookup of
   **Validation at collection**, as a collection error of the item's module naming the code, the node ID and the
   argument in the form of 4.1; the run exits non-zero and the module's tests do not run (serially no test runs;
   under `pytest-xdist` other modules may still run). IF `--contract-index` is given and the project lookup fails,
   THEN the plugin MUST fail collection the same way whatever the strict setting.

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
4. **Invalid arguments in the index**: WHILE strict validation is off, WHEN the plugin writes the `--contract-index`
   object, it MUST issue no `ContractMarkerWarning` and MUST carry `invalid`: one item per invalid or unresolved
   argument of **Validation at collection**, with `node`, `argument`, `code` and `message`, in collection order (an
   empty list when there is none), while `rules` lists every other argument's link, a valid argument of the same
   marker included.

### 3.3 `devkit docs evidence [ID]...`

1. **Evidence report**: `devkit docs evidence` MUST obtain its evidence only from one collection: first the run of
   `python -m pytest --collect-only -q --contract-index <temporary file>` with its own interpreter from the workspace
   root under the project's pytest configuration, deleting the temporary file before exiting, then the evidence
   sources `CAP-DOCS-contract-evidence#source-run` runs for its selection; it MUST report the merged index. pytest exit
   `0` or `5` (no tests collected) continues the collection; any other exit, or an unreadable index, is
   `EVIDENCE_COLLECTION_FAILED` carrying the last 40 lines of the collection output. The report reads the working tree,
   uncommitted edits included, and `head` names the workspace's HEAD commit.
2. **Plugin disabled**: IF pytest rejects `--contract-index` as an unrecognized argument (the project turned the
   plugin off), THEN the command MUST report `EVIDENCE_PLUGIN_DISABLED` and MUST NOT re-enable the plugin.
3. **Collection unavailable**: IF the interpreter running devkit cannot import pytest, THEN the command MUST report
   `EVIDENCE_COLLECTION_UNAVAILABLE` without running anything.
4. **Selection**: An `ID` argument MUST be the ID of a capability or invariant document (all its rules) or a rule ID
   (that rule), resolved before any collection runs; without `ID` every capability and invariant document that is not
   historical or of a terminal status is selected, whatever its namespace. `--area` keeps documents whose `area`
   contains the text (case-insensitive), `--uncovered` the rules with no counted test. Rules are reported in document
   ID order, then in document order, each once.
5. **Missing evidence is data**: WHEN the report is produced, the command MUST exit `0`, whatever the number of
   uncovered rules.
6. **Status in the report**: each reported rule MUST carry its status (3.4) and `marker`, and no work ID, and the
   summary MUST count the whole selection per status, each rule that has one
   (`CAP-DOCS-contract-evidence#status-without-a-source`). `covered`, `uncovered` and `--uncovered` keep their
   counted-test meaning, independent of status (an uncollected rule aside,
   `CAP-DOCS-contract-evidence#uncollected-in-the-summary`): a planned rule without tests is both `planned` and
   uncovered. `devkit docs evidence --area <text> --limit 0 --format json` is the per-area status report; it is never
   stored (`ADR-bare-planned-markers`).
7. **Area without a match**: IF `--area` is given and no document of the selection before it
   (`CAP-DOCS-contract-evidence#selection`) has an `area` containing the text, THEN the command MUST return the notice
   `EVIDENCE_AREA_NO_MATCH`, whose message names the text and whose `[FIX]` names the distinct non-empty areas of that
   selection, sorted; it MUST still produce the empty report and exit `0`, `--strict` included (`ARCH-08-1-agent-output`
   section 6). The match stays the one of `CAP-DOCS-contract-evidence#selection`: a capability ID area prefix such as
   `WT` is not matched.
8. **Area summary**: WHEN the report is produced, `devkit docs evidence` MUST count the computed statuses (3.4) of the
   whole selection after filtering and before paging per document `area`, printing one `[EVIDENCE_AREA: ...]` line
   per distinct area right before `[EVIDENCE_SUMMARY: ...]` and the same counts as the JSON list `summary.areas`, both
   sorted by area with an empty area first, written `-` in text and `""` in JSON; an empty selection prints no area
   line and an empty list.
9. **Invalid marker notice**: WHEN the pytest index of a `devkit docs evidence` call lists `invalid` items (**Invalid
   arguments in the index**), the command MUST return one warning `EVIDENCE_MARKER_INVALID` per item, in index order
   and whatever the selection, whose message names the argument and its code and whose `[TARGET]` is the node ID, and
   MUST still produce the report without those links.

### 3.4 Rule status

1. **Computed status**: a rule's status MUST be `planned` when its rule record's `marker` is `planned` (a malformed
   marker included, `CAP-DOCS-document-model` section 3.6), otherwise `partial` when the marker is `partial`,
   otherwise `linked` when at least one collected test of the rule counts (`CAP-DOCS-contract-evidence#counted-tests`,
   `CAP-DOCS-contract-evidence#source-index`), otherwise `unlinked`, except a rule
   `CAP-DOCS-contract-evidence#status-without-a-source` leaves without status. `linked` records only that a counted test
   names the rule, never that the test ran or verifies all of it; neither `linked` nor `unlinked` is shown without a
   collection of every source the command runs (`CAP-DOCS-contract-evidence#source-run`) except as
   `CAP-DOCS-contract-evidence#status-without-a-source` allows, and the counts stay beside the status, so a `planned` or
   `partial` rule with tests remains visible (`ADR-computed-rule-status`, `ADR-opt-in-contract-links`).
2. **Status selection**: `devkit docs evidence` MUST accept a repeatable `--status STATUS` naming `linked`,
   `unlinked`, `planned` or `partial`, keep only the rules whose computed status is one of them, and apply it with
   `--area` and `--uncovered` before paging, so the summary, the area lines, `[PAGE: ...]` and `total` count what it
   keeps; any other value is `ARGUMENT_INVALID` before any collection runs, and for `implemented`, `unverified` or
   `review` its `[FIX]` names `linked`, `unlinked` or that `review` is retired.
3. **Status is data**: WHEN a report or lookup is produced, the command MUST exit `0` whatever the statuses.
4. **No stored status**: the status MUST be computed on every call from one collection run; no status field, report
   file or cache of the collection is kept after the command exits.
5. **Planned capability**: WHILE the frontmatter `status` of a capability or invariant document is `planned`,
   `devkit docs evidence` and `devkit docs show` MUST give each of its rules, whatever its marker and counted tests,
   the status a `planned` marker gives (`CAP-DOCS-contract-evidence#computed-status`), and MUST report its `marker` as
   written; its test counts stay beside the status (`CAP-DOCS-document-model` section 3.1).
6. **Planned rule with a counted test**: WHEN `devkit docs evidence` or `devkit docs show` reports a rule whose marker
   is `planned` (a malformed one included) and at least one collected test of the rule counts
   (`CAP-DOCS-contract-evidence#counted-tests`), it MUST return one notice `RULE_PLANNED_LINKED` per such rule of its
   selection after filtering and before paging, naming the rule ID, with `[TARGET]` the rule's `<path>:<line>` and a
   `[FIX]` that removes the `[planned]` marker when the behavior is built and otherwise removes the test's link to the
   rule; the status stays `planned`, and the notice never changes the exit, `--strict` included
   (`ARCH-08-1-agent-output` section 6, `ADR-bare-planned-markers`).

### 3.5 `devkit docs show <ID>...`

1. **Rule arguments only**: Every argument MUST be a rule ID, a knowledge entry address or the ID or alias of a document of kind `capability`,
   `invariant`, `usecase`, `ux`, `architecture`, `decision`, `design`, `domain`, `operations` or `knowledge`, resolved through the
   shared resolution; all arguments MUST be resolved before any collection runs, and every failing argument MUST be
   reported (the resolution's code, or `ARGUMENT_INVALID` for a document of another kind) before the command exits `2`
   without collecting, and repeated arguments naming the same rule, entry or document are shown once, in first-argument
   order, with the first argument's alias.
2. **One collection per call**: the command MUST run exactly one collection
   (`CAP-DOCS-contract-evidence#evidence-report`, `CAP-DOCS-contract-evidence#plugin-disabled` and
   `CAP-DOCS-contract-evidence#collection-unavailable`) shared by every rule argument, and none when every argument
   names a document or knowledge entry.
3. **Lookup without collection**: IF the collection fails with `EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED`,
   `EVIDENCE_COLLECTION_UNAVAILABLE` or `EVIDENCE_SOURCE_FAILED`, THEN the command MUST still print the lookup of
   every rule with the status its `planned` or `partial` marker gives and none otherwise, null counts and no tests, and
   report the warning `RULE_EVIDENCE_UNCOLLECTED` naming the collection's code with that code's `[ACTION]`; a status
   that depends on counted tests is never shown without the pytest collection and every source
   `CAP-DOCS-contract-evidence#source-run` runs for the arguments, except as
   `CAP-DOCS-contract-evidence#status-without-a-source` allows for an unavailable source.
4. **Decisions cited in the rule**: the lookup MUST list the references inside the rule's extent whose target
   resolves to exactly one document of kind `decision` or `proposal-decision`, once each in first-citation order,
   with that document's status and path; a citation that resolves to nothing is left out without a notice
   (`RULE-document-reference` reports it).
5. **Rule entrypoints**: a rule MAY carry an indented continuation line in its extent starting with `Entrypoints:`
   followed by comma-separated code spans of workspace-relative files (`CAP-TRACE-code-entrypoints`). The lookup
   MUST list those that exist as files with source `rule`, then, for a rule of a capability, the capability's frontmatter `entrypoints` with
   source `document`. An item that breaks the path contract, is no code span, names a directory or does not exist
   MUST be left out with the warning `RULE_ENTRYPOINT_INVALID` naming the rule, the line and the item; no check
   blocks on it.
6. **Rule tests**: the lookup MUST list every collected test of the rule with `counted`, `reason`, `conditional` and
   `source`, in the order of `CAP-DOCS-contract-evidence#source-in-the-report`, as 3.3 reports them, and no result.
7. **Rule text as written**: the lookup MUST carry the rule's lines from its item line to the end of its extent as
   written, marker included, and its `status` and `marker`, and no work ID or work status (`ADR-bare-planned-markers`).
8. **Lookup is data**: WHEN the lookup is produced, a degraded one included, the command MUST exit `0`; warnings
   exit `1` only under `--strict`.
9. **Document lookup**: WHEN an argument names a document, the lookup MUST carry the document's ID, kind, declared
   status, path and title and its active-work items (`CAP-DOCS-document-lookup` section 3.7), and no rule text,
   decision, entrypoint or test.
10. **Active work of a rule's capability**: WHEN an argument names a rule, the lookup MUST carry the active-work items
    of the rule's document, the same items a document argument naming that document gets, printed once per document
    whatever the number of its rules shown.
11. **Active work beside markers**: the command MUST compute the active-work items independently of the rule's
    in-text marker, so neither changes the other's reported value.
12. **Lookup with an unavailable source**: IF a source the command runs is unavailable
    (`CAP-DOCS-contract-evidence#unavailable-source`) and the rest of the collection succeeds, THEN the command MUST
    print the lookup of every rule with the tests of the pytest collection and of the other sources and the status
    `CAP-DOCS-contract-evidence#status-without-a-source` gives, and return the source's `EVIDENCE_SOURCE_UNAVAILABLE`
    warning instead of `RULE_EVIDENCE_UNCOLLECTED`.
13. **Followed invariants in the lookup**: WHEN an argument names a capability or a rule of one, the lookup MUST list
    each invariant document in the capability's `invariants` with its ID, declared status, path and rule count, once
    per capability, and MUST NOT print the text of its rules. An ID that does not resolve is listed as unresolved
    (`ADR-invariant-documents`).
14. **Entrypoints of an invariant rule**: WHEN an argument names a rule of an invariant document, the lookup MUST list
    the files of the rule's own `Entrypoints:` line only, because an invariant document declares no `entrypoints`.

15. **Separate test collection**: IF an invocation combines a knowledge address and a rule ID, THEN show
    MUST return `ARGUMENT_INVALID` with separate example invocations before test collection.
16. **Read knowledge**: WHEN showing knowledge, show MUST return the canonical address, topic, type, path,
    line, title, parent active work and selected Markdown with evidence in both formats.
    Select the full document for a bare ID and only the entry extent for an entry address.
    Count Markdown lines as the scanner does, leaving Unicode text separators inside their lines.
17. **No test status for entries**: WHEN the arguments contain only documents and knowledge entries, show
    MUST skip collection. Preserve rule-only invocation behavior.

### 3.6 Workspace configuration

1. **Workspace configuration**: in this repository every `[tool.pytest.ini_options]` MUST add `--strict-markers`
   and none sets `required_plugins`; only `packages/devkit-dist/pyproject.toml` and
   `libs/devkit-core/pyproject.toml` declare the `contract` marker in `markers`, so `just test-dist` and the
   smoke foundation-only stage (no `devkit-docs`) accept their markers unvalidated while every workspace run, those
   packages' runs included, loads the plugin and validates them. A `contract` marker in any other configuration's run
   without the plugin fails collection as an unregistered marker.
   `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`

### 3.7 Evidence sources

Scope: all
Applies: global/intent/evidence-availability

An evidence source is a project command that collects tests of a suite pytest does not collect and writes their
rule IDs in the index format of 4.5. Devkit runs a scoped source only for the capabilities it declares.
It validates and merges the results, reports a missing toolchain as unavailable and drops an invalid key
with a warning (`ADR-external-evidence` §4). The writer of a source belongs to the project; the viewer's is in
`CAP-VIEW-repository-viewer` section 6.

1. **Evidence sources**: `[tool.docs.evidence]` of `.devkit/config.toml` MAY declare evidence sources as
   `[[tool.docs.evidence.sources]]` entries with exactly the keys `name` (lower-case letters, digits and `-`, unique,
   never `pytest`), `command` (a non-empty array of strings), and optionally `cwd` (an existing workspace-relative
   directory in canonical form, default the workspace root), `setup` (one line naming how to make the source
   runnable) and `capabilities` (a non-empty array of unique capability IDs, each resolving through the shared
   resolution to one capability document, an alias counting as its canonical ID). IF an entry is malformed, an ID of
   `capabilities` included, THEN `devkit docs evidence` and `devkit docs show` MUST fail with `DOCS_CONFIG_INVALID`
   naming the value, before any collection runs; the shape of the `evidence` table itself belongs to
   `CAP-DOCS-namespaces` section 3.1.
2. **Source run**: WHEN the pytest run of `CAP-DOCS-contract-evidence#evidence-report` has yielded its index, the
   command MUST run once, in declaration order, each declared source that has no `capabilities` or whose `capabilities`
   hold a capability of the command's selection, and no other source: for `devkit docs evidence` the capabilities of the
   rules `CAP-DOCS-contract-evidence#selection` selects after `--area`, before `--uncovered` and `--status`; for
   `devkit docs show` the capabilities of its rule arguments. It MUST run each as its `command` argument list without a
   shell from its `cwd`, capturing its standard output and error without forwarding them, with `DEVKIT_CONTRACT_INDEX`
   set to the absolute path of a fresh file per source in a temporary directory outside the workspace and
   `DEVKIT_WORKSPACE_ROOT` set to the absolute workspace root, and MUST delete that directory before exiting, whatever
   happened.
3. **Source index**: A source MUST write to `DEVKIT_CONTRACT_INDEX` one JSON object of the `--contract-index` format
   (4.5) whose `rules` keys are the rule IDs as its tests write them and whose `collected` counts the tests the
   source collected; devkit MUST take each test's `node`, `counted`, `reason` and `conditional` as written and
   evaluate no runner mode, and a source test with `counted` true counts for
   `CAP-DOCS-contract-evidence#computed-status` as a counted test of `CAP-DOCS-contract-evidence#counted-tests` does.
4. **Source validation**: IF a `rules` key of a source's index is not a rule ID or does not resolve, THEN that key
   MUST NOT count for any rule, and `devkit docs evidence` MUST return one warning `EVIDENCE_MARKER_INVALID` (the
   invalid-link warning of `CAP-DOCS-contract-evidence#invalid-marker-notice`) per such key, whose message names the
   source, the key and its code (`CONTRACT_MARKER_INVALID`, or the shared resolution's code of
   `CAP-DOCS-contract-evidence#validation-at-collection`) and whose `[TARGET]` is the first node carrying it, and MUST
   still produce the report; it MUST report an item of the `invalid` list a source's index may carry (4.5) the same way,
   and never fail with `EVIDENCE_SOURCE_FAILED` for a key. `devkit docs show` returns no such warning. A key written
   with a document alias MUST count under its canonical rule ID (`CAP-DOCS-contract-evidence#canonical-ids`), and a test
   listed under two keys of one rule MUST count once.
5. **Source failure**: IF a source's command cannot start while it is not unavailable
   (`CAP-DOCS-contract-evidence#unavailable-source`), exits other than `0` and `69`, or exits `0` and leaves at
   `DEVKIT_CONTRACT_INDEX` no file or one that is not a valid object of the 4.5 format, THEN `devkit docs evidence` MUST
   fail with `EVIDENCE_SOURCE_FAILED` (exit `2`) naming the source and carrying the last 40 lines of its output (or the
   start error), with the source's `setup` as `[FIX]` when it is declared, and MUST NOT report without the source.
6. **Source in the report**: Every reported test MUST name its source, `pytest` for the run of
   `CAP-DOCS-contract-evidence#evidence-report` and the source's `name` otherwise, as `source=<name>` in
   `[EVIDENCE_TEST: ...]` and as `"source"` in each `tests` item of the `evidence` and `show` JSON; a rule's tests MUST
   be listed with the pytest tests first in collection order, then each source's in declaration order of the sources and
   sorted by node within a source, and `collected` MUST be the sum of the items every source that ran collected.
7. **Source scope enforcement**: IF a source that declares `capabilities` writes a `rules` key whose canonical rule
   belongs to a document outside them, a rule of an invariant document included, THEN that key MUST NOT count for any rule, and the command MUST report it as
   `CAP-DOCS-contract-evidence#source-validation` reports an invalid key, with the code `EVIDENCE_SOURCE_OUT_OF_SCOPE`,
   so a source skipped by `CAP-DOCS-contract-evidence#source-run` can never have held evidence of a selected rule.
8. **Unavailable source**: IF a source's command exits `69`, or its first element contains no `/` and names no
   executable found on `PATH`, THEN the source is unavailable: the command MUST ignore any index it wrote, continue
   the collection without its tests and return one warning `EVIDENCE_SOURCE_UNAVAILABLE` per unavailable source,
   whose message names the source and its `capabilities` (or every capability) and carries the last 40 lines of its
   output, with the source's `setup` as `[FIX]` when it is declared; the report exits `0`, `1` under `--strict`.
9. **Status without a source**: WHEN a source is unavailable, a selected rule of a capability in its `capabilities`
   (any rule when it declares none) MUST keep its computed status only when it has a counted test or
   `CAP-DOCS-contract-evidence#computed-status` and `CAP-DOCS-contract-evidence#planned-capability` give it `planned` or
   `partial`, and MUST otherwise have no status instead of the status `CAP-DOCS-contract-evidence#computed-status`
   gives: `status=-` in text and `null` in JSON, matched by no `--status` value. Such a rule is uncollected;
   `CAP-DOCS-contract-evidence#status-in-the-report`'s per-status count does not include it.
10. **Uncollected in the summary**: `devkit docs evidence` MUST always report `uncollected=<n>` after the status
    counts in `[EVIDENCE_SUMMARY: ...]` and `"uncollected"` in the JSON `summary`, `0` when no source is unavailable,
    so the status counts and `uncollected` add up to `rules`; an uncollected rule counts as neither `covered` nor
    `uncovered`, and `--uncovered` does not keep it.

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
| Strict option | `--contract-strict` (any run) |
| Strict ini option | `contract_strict = true` |
| Opt-out | `-p no:devkit-contract` in `addopts`, or `PYTEST_DISABLE_PLUGIN_AUTOLOAD` |

A warning (category `ContractMarkerWarning`) reads `<CODE> <node ID> argument=<argument>: <message>`, then an
indented `fix: <fix>` line and the opt-out sentence; a failing project lookup reads `<CODE> <rootpath>: contract
markers were not validated: <message>` in place of the first line. A collection error, under strict validation or when
the project's warning filters escalate the warning (**Escalated warning**), reads `ERROR collecting <module>`, then
the header line `devkit-contract: invalid contract markers in <module>`, one line per invalid argument
`<CODE> <node ID> argument=<argument>: <message>`, each followed by an indented `fix: <fix>` line, and the opt-out
sentence last.

### 4.2 Commands

```text
devkit docs evidence [ID]... [-a/--area TEXT] [--uncovered] [--status STATUS]... [-n/--limit N] [--offset N] [-w ROOT]
    [--format text|json] [-q] [-v] [--strict]
devkit docs show <ID>... [-w ROOT] [--format text|json] [-q] [-v] [--strict]
```

For `show`, `<ID>` is a rule ID, Living Spec document ID, knowledge ID or entry address (`CAP-DOCS-contract-evidence#rule-arguments-only`).

`--limit` defaults to `20` (`0` for all). The project's pytest configuration selects the test paths; they are not
an option.

### 4.3 Text output of `evidence`

```text
[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n> status=<status|-> marker=planned|partial|-]
[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no source=<name>]
[EVIDENCE_AREA: <area|-> rules=<n> linked=<n> unlinked=<n> planned=<n> partial=<n>]
[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> linked=<n> unlinked=<n> planned=<n> partial=<n> uncollected=<n> collected=<n> head=<commit>]
[PAGE: total=<n> offset=<n> limit=<n> count=<n> next=<n|->]
[NEXT_CMD: uv run devkit docs evidence ... --offset <n>]
```

One `[RULE_EVIDENCE: ...]` line per rule of the page, `status=-` for an uncollected rule
(`CAP-DOCS-contract-evidence#status-without-a-source`); `[EVIDENCE_TEST: ...]` lines follow only a rule an `ID` argument
named; `source` is `pytest` or the name of the evidence source that collected the test
(`CAP-DOCS-contract-evidence#source-in-the-report`). One `[EVIDENCE_AREA: ...]` line per area of the whole
selection (`CAP-DOCS-contract-evidence#area-summary`) precedes the summary; its `rules` counts the area's uncollected
rules and its status counts do not. `[EVIDENCE_SUMMARY: ...]` covers the whole selection: `covered` rules have at least
one counted test, `uncovered` rules none and are not uncollected, the four status counts and `uncollected` (always
printed, `0` without an unavailable source, `CAP-DOCS-contract-evidence#uncollected-in-the-summary`) add up to `rules`,
`collected` is the number of items every source that ran gathered and `head` the workspace commit (`-` outside Git).
`[PAGE: ...]` and `[NEXT_CMD: ...]` follow `ARCH-08-1-agent-output` section 3; an empty selection prints no area line
and still prints the summary with `rules=0` and `[PAGE: ...]` with `count=0`.

### 4.4 Text output of `show`

```text
[RULE_STATUS: <rule ID> status=<status|-> marker=planned|partial|- counted=<n|-> excluded=<n|-> conditional=<n|-> document=<document ID> document_status=<status> path=<path> line=<n> name="<name>"]
[RULE_DECISION: <rule ID> decision=<ID> status=<status> path=<path>]
[RULE_ENTRYPOINT: <rule ID> path=<path> source=rule|document]
[EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no source=<name>]
[DOCUMENT_SHOW: <document ID> kind=<kind> status=<status> path=<path> title="<title>"]
[INVARIANT_SHOW: <CAP ID> document=<INV ID> status=<status|unresolved> rules=<n|-> path=<path|->]
[ACTIVE_WORK: <document ID> work=<PROP or SPEC ID> kind=proposal|spec status=<status> ref=<branch|-> via=targets|reconcile|owns]
[RULE_SHOW: rules=<n> documents=<n> collected=<n|-> head=<commit|->]
[RULE_TEXT: <rule ID> lines=<n>]
<the n lines of the rule as written>
```

First the result lines of every rule in argument order, then a `[DOCUMENT_SHOW: ...]` line for each ordinary document or a knowledge block for each knowledge argument
in argument order, then the `[INVARIANT_SHOW: ...]` lines of each capability that an argument or its rule names,
then the `[ACTIVE_WORK: ...]` lines of each named document and of each rule's document, once
per document, documents in first-argument order (`ref=-` for the current checkout, `via` that of the item's path that
matched the document), then `[RULE_SHOW: ...]`, then one `[RULE_TEXT: ...]` block per rule; only rule text and knowledge blocks carry raw lines. `[RULE_STATUS: ...]` and `[DOCUMENT_SHOW: ...]` append `alias=<alias>` when the
argument used one, as `[CAP_RULE: ...]` does; a kind with no item prints no line, so a document without active work
prints no `[ACTIVE_WORK: ...]` line. Without a collection the counts and `collected` are `-` and no
`[EVIDENCE_TEST: ...]` line is printed; without a rule argument `collected` is `-`. With an unavailable source
(`CAP-DOCS-contract-evidence#lookup-with-an-unavailable-source`) the counts are printed and `status=-` marks a rule
`CAP-DOCS-contract-evidence#status-without-a-source` leaves without status.

A knowledge result opens with `[KNOWLEDGE: <address> document= topic= type= path= line= title= lines=]`
and any `alias`, followed by the indicated number of Markdown lines.

### 4.5 JSON and index

`evidence --format json` prints one object:
`{"head", "summary": {"rules", "covered", "uncovered", "uncollected", "collected", "statuses": {"linked", "unlinked",
"planned", "partial"}, "areas": [{"area", "rules", "statuses"}]}, "rules": [{"id", "document", "status", "marker",
"tests": [{"node", "counted", "reason", "conditional", "source"}]}], "total", "offset", "limit", "next",
"notices"}`; `tests` and `uncollected` are always present, a rule's `status` is `null` when it is uncollected
(`CAP-DOCS-contract-evidence#status-without-a-source`), and `areas` is sorted by area with an empty area first as `""`,
each `statuses` holding the four keys.

`show --format json` prints one object `{"head", "collected", "rules": [{"id", "document", "slug", "name", "path",
"line", "document_status", "alias", "status", "marker", "counted", "excluded", "conditional", "decisions": [{"id", "status", "path"}], "entrypoints": [{"path", "source"}], "tests": [{"node",
"counted", "reason", "conditional", "source"}], "text"}], "documents": [{"id", "kind", "status", "path", "title",
"alias"}], "invariants": [{"capability", "document", "status", "rules", "path"}], "active_work": {"<document ID>": [{"id", "kind", "status", "ref", "via"}]}, "notices"}`; list keys,
`documents`, `invariants` and `active_work` are always present (`rules` and `path` are `null` for an unresolved item of
`invariants`; `active_work` holds every named document and every document of a named rule, an
empty list when it has no item) and absent scalars are `null`. On argument errors it prints `{"errors", "notices"}`
instead.

For knowledge, each `documents` item gives `id` (canonical address), `document` (parent),
`kind`, `topic`, `type`, `path`, `line` (1 for the file or the entry heading line),
`title` (the entry name when selected), `alias` and selected `text`. Look up `active_work` by parent ID.

The `--contract-index` file is one object `{"version": 1, "collected": <n>, "rules": {"<rule ID>": [{"node",
"counted", "reason", "conditional"}]}, "invalid": [{"node", "argument", "code", "message"}]}`, rules under their
canonical IDs, tests and `invalid` items in collection order;
`devkit_docs.features.evidence.usecases.collect` returns the merged index to later reports. An evidence source writes
the same object with its rule IDs as its tests write them (`CAP-DOCS-contract-evidence#source-index`) and may omit
`invalid`; devkit reports each `invalid` item a source writes as an invalid key
(`CAP-DOCS-contract-evidence#source-validation`). The `source` of a report item is never in an index.

This repository declares the viewer's Vitest suite as a source scoped to the viewer's capability:

```toml
[[tool.docs.evidence.sources]]
name = "viewer"
command = ["bash", "scripts/viewer.sh", "contract-index"]
setup = "just viewer install"
capabilities = ["CAP-VIEW-repository-viewer"]
```

### 4.6 Exit codes

`0` when the report or lookup is produced, uncovered rules, every status, a document-only `show` (no collection runs)
and a lookup without collection (any failure `CAP-DOCS-contract-evidence#lookup-without-collection` names,
`EVIDENCE_SOURCE_FAILED` included) included; `2` on any error code below. Warnings, `EVIDENCE_MARKER_INVALID` and
`EVIDENCE_SOURCE_UNAVAILABLE` (a report or lookup with an unavailable source) included, exit `0` (`1` under `--strict`);
the notices `EVIDENCE_AREA_NO_MATCH` and `RULE_PLANNED_LINKED` never change the exit. A pytest run with an invalid
marker exits by its test results; it exits non-zero (`2` serially, as any collection error) only under strict validation
or when the project's warning filters escalate the warning (**Escalated warning**).

### 4.7 Error codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `CONTRACT_MARKER_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.ContractMarkerInvalidError` | Collection: a `contract` marker with no argument, a keyword argument, a non-string argument or an argument that is not a rule ID (`CAP-DOCS-contract-evidence#validation-at-collection`); a `ContractMarkerWarning` by default, a collection error under strict validation or when the project's warning filters escalate it (**Escalated warning**), and an `invalid` index item with `--contract-index`. |
| `EVIDENCE_COLLECTION_FAILED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionFailedError` | `evidence` (for `show`, the cause `RULE_EVIDENCE_UNCOLLECTED` names): pytest exited other than `0` or `5`, or wrote no readable index; the message carries the bounded output, including any `CONTRACT_MARKER_INVALID` or `DOCS_*` lines. |
| `EVIDENCE_PLUGIN_DISABLED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidencePluginDisabledError` | `evidence` (for `show`, a cause): the project runs pytest with `-p no:devkit-contract` or autoload off; `[ACTION]` says the project opted out of contract evidence and that removing the opt-out collects it. |
| `EVIDENCE_SOURCE_FAILED` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceSourceFailedError` | `evidence` (for `show`, a cause): a run source is broken: it could not start while not unavailable, exited other than `0` and `69`, or exited `0` with no valid index; the message names the source and carries the last 40 lines of its output or the start error; `[FIX]` is the source's `setup` when declared (`CAP-DOCS-contract-evidence#source-failure`). |
| `EVIDENCE_SOURCE_UNAVAILABLE` | `WARNING` | `devkit_docs.features.evidence.models.errors.EvidenceSourceUnavailableWarning` | `evidence`, `show` and the area rollup's `with_evidence` option: a run source exited `69` or its bare command is not on `PATH` (`CAP-DOCS-contract-evidence#unavailable-source`); the message names the source and its `capabilities` (or every capability) and carries the last 40 lines of its output; `[FIX]` is the source's `setup` when declared. |
| `EVIDENCE_COLLECTION_UNAVAILABLE` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.features.evidence.models.errors.EvidenceCollectionUnavailableError` | `evidence` (for `show`, a cause): pytest cannot be imported by the interpreter running devkit; `[ACTION]` names `uv run devkit docs evidence`. |
| `DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE` | `ERROR` | `devkit_docs.base.errors` | Collection: an unresolved marker argument; `evidence` and `show`: an unresolved argument (`CAP-DOCS-document-lookup` 4.5). |
| `DOCS_ENTRY_UNRESOLVED`, `DOCS_ENTRY_DUPLICATE` | `ERROR` | `devkit_docs.base.errors` | An invalid, missing or repeated entry key in show. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | `evidence`: a negative `--limit` or `--offset`, an `ID` naming a document of a kind without rules, or an unknown `--status` value (`CAP-DOCS-contract-evidence#status-selection`; the retired `implemented`, `unverified` and `review` included), before any collection; `show`: a mixed knowledge and rule request or an argument naming a document of a kind outside `CAP-DOCS-contract-evidence#rule-arguments-only`. |
| `RULE_EVIDENCE_UNCOLLECTED` | `WARNING` | `devkit_docs.features.evidence.models.errors.RuleEvidenceUncollectedWarning` | `show` and the area rollup's `with_evidence` option (`CAP-DOCS-document-lookup#evidence-opt-in`): the collection failed with the code the message names; `show` printed its lookup without tests and the rollup reports linked and unlinked counts `null` (`CAP-DOCS-contract-evidence#lookup-without-collection`), for example after `EVIDENCE_SOURCE_FAILED`; `[ACTION]` is that code's. |
| `RULE_ENTRYPOINT_INVALID` | `WARNING` | `devkit_docs.features.evidence.models.errors.RuleEntrypointInvalidWarning` | `show`: an `Entrypoints:` item left out (`CAP-DOCS-contract-evidence#rule-entrypoints`); `[TARGET]` is `<path>:<line>`. |
| `EVIDENCE_AREA_NO_MATCH` | `NOTICE` | `devkit_docs.features.evidence.models.errors.EvidenceAreaNoMatchNotice` | `evidence`: `--area` keeps no document of the selection (`CAP-DOCS-contract-evidence#area-without-a-match`); `[TARGET]` is `--area` and `[FIX]` names the selection's areas. |
| `RULE_PLANNED_LINKED` | `NOTICE` | `devkit_docs.features.evidence.models.errors.RulePlannedLinkedNotice` | `evidence` and `show`: a `planned`-marked rule, a malformed marker included, has at least one counted test (`CAP-DOCS-contract-evidence#planned-rule-with-a-counted-test`); `[TARGET]` is `<path>:<line>`; the status stays `planned` and the exit code is unchanged. |
| `EVIDENCE_MARKER_INVALID` | `WARNING` | `devkit_docs.features.evidence.models.errors.EvidenceMarkerInvalidWarning` | `evidence`: an `invalid` item of the pytest index (`CAP-DOCS-contract-evidence#invalid-marker-notice`), or a source key that is not a rule ID, does not resolve or lies outside the source's `capabilities`, or an `invalid` item of a source's index (`CAP-DOCS-contract-evidence#source-validation` and `CAP-DOCS-contract-evidence#source-scope-enforcement`), its link dropped; the message names the argument or key and its code (`CONTRACT_MARKER_INVALID`, a `DOCS_*` resolution code or `EVIDENCE_SOURCE_OUT_OF_SCOPE`), and the source for a source key; `[TARGET]` is the node ID. |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `evidence` and `show`: a malformed `[[tool.docs.evidence.sources]]` entry, a malformed or unresolved `capabilities` value or one naming a document that is not a capability included, before any collection (`CAP-DOCS-contract-evidence#evidence-sources`); the `[tool.docs]` shape itself: `CAP-DOCS-namespaces`. |
| `DOCS_DOCUMENT_INVALID` | `WARNING` | `devkit_docs.base.errors.DocumentInvalidWarning` | `evidence` and `show`: a file the index left out. |
| `DOCS_OVERLAY_FAILED` | `WARNING` | `devkit_docs.base.errors.OverlayFailedWarning` | `show`: a `devkit.docs.active_work` provider was left out (`CAP-DOCS-document-lookup` 4.5). |
| `DOCS_ACTIVE_WORK_PARTIAL` | `NOTICE` | `devkit_docs.base.errors.ActiveWorkPartialNotice` | `show`: a provider skipped sources (`CAP-DOCS-document-lookup` 4.5); the exit code is unchanged. |

## 5. Example

A workspace with capability CAP-A-x (area `a`, rules First, Second and Third) and these tests:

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
[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=-]
[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unlinked marker=-]
[RULE_EVIDENCE: CAP-A-x#third counted=0 excluded=0 conditional=0 status=unlinked marker=-]
[EVIDENCE_AREA: a rules=3 linked=1 unlinked=2 planned=0 partial=0]
[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 linked=1 unlinked=2 planned=0 partial=0 uncollected=0 collected=2 head=0308f4ab4c2e...]
[PAGE: total=3 offset=0 limit=20 count=3 next=-]
```

and `--format json` prints the same report as
`{"head": "0308f4ab4c2e...", "summary": {"rules": 3, "covered": 1, "uncovered": 2, "uncollected": 0, "collected": 2, "statuses":
{"linked": 1, "unlinked": 2, "planned": 0, "partial": 0}, "areas": [{"area": "a", "rules": 3, "statuses": {"linked": 1,
"unlinked": 2, "planned": 0, "partial": 0}}]}, "rules": [{"id": "CAP-A-x#first", "document":
"CAP-A-x", "status": "linked", "marker": null, "tests": [{"node": "tests/test_a.py::test_one",
"counted": true, "reason": null, "conditional": false}, {"node": "tests/test_a.py::test_two", "counted": false,
"reason": "xfail", "conditional": false}]}, {"id": "CAP-A-x#second", "document": "CAP-A-x", "status": "unlinked",
"marker": null, "tests": []}, {"id": "CAP-A-x#third", "document": "CAP-A-x", "status": "unlinked",
"marker": null, "tests": []}], "total": 3, "offset": 0, "limit": 20, "next": null, "notices": []}`.

`uv run devkit docs show CAP-A-x#first` prints, when rule First cites ADR-a and the capability declares the
entrypoint `src/x.py`:

```text
[RULE_STATUS: CAP-A-x#first status=linked marker=- counted=1 excluded=1 conditional=0 document=CAP-A-x document_status=active path=docs/behavior/capabilities/a/CAP-A-x.md line=12 name=First]
[RULE_DECISION: CAP-A-x#first decision=ADR-a status=accepted path=docs/direction/decisions/ADR-a.md]
[RULE_ENTRYPOINT: CAP-A-x#first path=src/x.py source=document]
[EVIDENCE_TEST: tests/test_a.py::test_one rule=CAP-A-x#first counted=yes reason=- conditional=no source=pytest]
[EVIDENCE_TEST: tests/test_a.py::test_two rule=CAP-A-x#first counted=no reason=xfail conditional=no source=pytest]
[RULE_SHOW: rules=1 documents=0 collected=2 head=0308f4ab4c2e...]
[RULE_TEXT: CAP-A-x#first lines=1]
1. **First**: the first rule (ADR-a).
```

`uv run devkit docs show CAP-A-x` looks the capability up without a collection; with a spec SPEC-a open on its
`dev-a` branch whose `reconcile.md` targets the capability, it prints:

```text
[DOCUMENT_SHOW: CAP-A-x kind=capability status=active path=docs/behavior/capabilities/a/CAP-A-x.md title=X]
[ACTIVE_WORK: CAP-A-x work=SPEC-a kind=spec status=in-progress ref=dev-a via=reconcile]
[RULE_SHOW: rules=0 documents=1 collected=- head=0308f4ab4c2e...]
```

With a declared source `web` whose index lists `web/a.test.ts::renders` under the alias key CAP-A-old#second,
`uv run devkit docs evidence CAP-A-x#second` prints:

```text
[RULE_EVIDENCE: CAP-A-x#second counted=1 excluded=0 conditional=0 status=linked marker=-]
[EVIDENCE_TEST: web/a.test.ts::renders rule=CAP-A-x#second counted=yes reason=- conditional=no source=web]
[EVIDENCE_AREA: a rules=1 linked=1 unlinked=0 planned=0 partial=0]
[EVIDENCE_SUMMARY: rules=1 covered=1 uncovered=0 linked=1 unlinked=0 planned=0 partial=0 uncollected=0 collected=3 head=0308f4ab4c2e...]
[PAGE: total=1 offset=0 limit=20 count=1 next=-]
```

With that source declared with `capabilities = ["CAP-A-x"]` and its command not on `PATH`,
`uv run devkit docs evidence CAP-A-x CAP-B-y` prints rule First linked by its pytest test, rule Second without status
and rule Only of CAP-B-y, outside the scope, unlinked, followed on stderr by the warning `EVIDENCE_SOURCE_UNAVAILABLE`
(exit `0`, `1` under `--strict`):

```text
[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=-]
[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=- marker=-]
[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=-]
[EVIDENCE_AREA: a rules=2 linked=1 unlinked=0 planned=0 partial=0]
[EVIDENCE_AREA: b rules=1 linked=0 unlinked=1 planned=0 partial=0]
[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=1 linked=1 unlinked=1 planned=0 partial=0 uncollected=1 collected=2 head=0308f4ab4c2e...]
[PAGE: total=3 offset=0 limit=20 count=3 next=-]
```
