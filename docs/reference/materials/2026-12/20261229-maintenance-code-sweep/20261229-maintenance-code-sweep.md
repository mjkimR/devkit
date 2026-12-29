---
id: MAT-maintenance-code-sweep
title: Maintenance sweep of devkit since the graph CLI review
summary: "9 P1 and 2 P2 findings across command behavior, lookup cost, tests and guidance. No changes applied."
created_at: 2026-12-29
---

# [MAT-maintenance-code-sweep] Maintenance sweep of devkit since the graph CLI review

**9 P1 · 2 P2 · 0 P3** across the reviewed paths. Coverage gaps remain.

**Outcome** `decided`. On 2026-12-29 the project owner answered the numbered decision request by
accepting all eleven recommendations, with the reasons, scope, exclusions and proof recorded below.
The sweep itself made no changes. A separate implementation follows this decision.

| Area | P1 | P2 | P3 | Dropped leads |
| --- | ---: | ---: | ---: | ---: |
| CLI | 0 | 0 | 0 | 3 |
| Cleanup | 1 | 1 | 0 | 16 |
| Performance | 1 | 0 | 0 | 1 |
| Tests | 4 | 1 | 0 | 9 |
| Docs drift | 3 | 0 | 0 | 4 |
| Total | 9 | 2 | 0 | 33 |

The most immediate behavior issue is inconsistent file selection in `shared map`. A six-owner lookup also
repeated declaration analysis, accounting for an estimated 43% in one controlled comparison. Five tests
can accept incorrect results. Three current instructions can mislead a reader.

## Scope and evidence

The user requested the recommended local devkit sweep in parallel with one decision round. The run identifier is
`20261229-maintenance-code-sweep`. The repository was `/Users/mj/workspace/workbench/repos/devkit` on `main`.
All unqualified sites below refer to **H** at intake and presentation, `a377a71dd6b6d6854bea0f65d23d822f1f59dab0`.
The previous checkpoint **B** was `2565c8ed6c62629bf034a2c08cf443b4fa1066db`.
`git diff --name-status -M B H` returned 3,229 rows (1,274 A, 568 M, 1,212 R, 175 D).
**L** means the 2,329 destination paths after excluding deletes and 725 content-identical moves. Deleted paths
and pure moves informed history and caller checks. Active reads could cross L to check the current owner.
Intake `git status --short -uall` was empty, with no staged, unstaged or untracked versions to fingerprint.

The scopes were the registered CLI, implementation cleanup, lookup and indexing performance, tests and current
documentation drift. Guidance cleanup, compression, splitting, other repositories and MCP review were excluded.
Registration discovery did not establish an owned MCP server. The host ran probes and measurements serially.
Finders read in parallel within each area. Each multi-batch area had an independent cross-batch review.
Isolation relied on instructions and checkout comparison. No source edits, installation, CI dispatch or integration.

The preceding `MAT-graph-cli-code-sweep` recorded 31 decisions, no pending or unchanged Keep rows. Rechecks included
graph pagination, replacement and filtered help, task intake and outcomes (1–9), shared parsing, policy and dependencies
(10–16), viewer and guidance changes (17–23), native test selection (24–28) and references (29–31).
`graph changes` rejected `--refresh`, `--check` and `--detail` with 2. Search help names `devkit-docs[search]`.
The deferred part of 13 now has a shared parser. `governance/services/ownership.py:227–235` calls
`workflow/repositories/unit/decisions.py:95` and retains stricter author and note checks for retirement.
No repeated finding survived. This was a source recheck, without replaying all historical acceptance experiments.

### Reading the coverage tables

Paths are relative to the repository. **Docs**, **Agt**, **Dev** and **Dist** stand for `packages/devkit-docs`,
`packages/devkit-agt`, `packages/devkit-development` and `packages/devkit-dist`.
**D** is `Docs/src/devkit_docs/features/documents`, **G** is `Agt/src/devkit_agt`, **A** is
`Dev/src/devkit_adaptive`, **S** is `Dev/src/devkit_spec`, **V** is `extensions/devkit-viewer/frontend/src`.
**R** is `docs/reference/development/reference`. A grouped row applies to every named group and batch,
with findings assigned only to their named batch. All L sets were inventoried. Search and structural scans cover
the assigned sets, detailed reading covers the named sites, tests and callers. Other paths in each set lack
line-by-line review. A gap includes any confirmed keys. Proof means requirements for a future change.
No post-change proof ran during this sweep.

## CLI

Shared probe C started at `Dist/pyproject.toml:26–27` and walked the installed Click tree, group help and
completion with the actual mounted plugins. Full paths were the registration keys. No mismatch among public
nodes, 9 hidden entries. Qualified longest-path searches across tracked callers, tests, scripts, workflows,
guides and recovery instructions excluded own definitions and historical evidence. All leaves had references.
Four group-only paths had qualified child uses. External usage frequency is unknown.

| Batch | Assigned and read registration paths, plus focused implementations | High |
| --- | --- | ---: |
| C1 | `devkit docs` subtree, `D/cli/`, evidence, remarks, invariant models, choices/graph/knowledge use cases | 22 |
| C2 | `devkit adaptive` and `devkit spec`, A and S CLI adapters and feature commands, task intake skill and test | 36 |
| C3 | `devkit` exec, gate, generated, integration, rules, run, shared, workflow, worktree in G, `shared/usecases/map.py:70–86`, `worktree/cli.py:54–84` | 52 |
| C4 | root and all remaining registered paths, `Dist/src/devkit_dist/{cli.py,adapters/cli.py,features/distribution/cli/,features/host/cli.py}`, viewer and dispatch registrations | 40 |

| Groups C1–4 | Result |
| --- | --- |
| 1 Locate | clean, 150 unique paths |
| 2 Review | gap, output size, usage and all flag combinations were not measured for every operation |
| 3 Usage | clean for available static fallback. No external telemetry. |
| 4 Rating | clean, High 150. No Medium, Low or output rows. |
| 5 Removal proof | N/A, no removal |

Removal funnel 0 candidates, 0 eliminated, 0 removable. Three other leads dropped. Scalar `docs choices --owner`
last-wins is preserved by `ab0aac87d` outside path queries. Reversing two owners reversed the winning output,
and a repeated owner with a path exited 2. `shared map` needs function counts even without detail.
Worktree recovery uses scalar switches. Comparison also confirmed that configuration provenance and task
selection have different inputs and results. No P3.

## Code cleanup

K covers production `py`, `ts`, `svelte`, `js`, `sh` and `rs` paths in L excluding tests and static output.
Shared scans covered structure, strings, environment reads, debug remains, copy candidates and six-month
history (8,705 history records). No configured dead-code or cycle detector was identified. No installation.
The leftover-name scan returned tier-owned `test_spec_new.py` files. The environment lead `GITHUB_REPOSITORY`
is a runner input. The scan did not establish a two-way match for every dynamic key.

| Batch | Assignment and focused reads | Paths | Churn and decisions |
| --- | --- | ---: | --- |
| K1 | D | 47 | `index.py` 18 changes, paired choices files 11. Read memo, selection, graph, search and purpose traversal. |
| K2 | remaining Docs | 66 | `document_reference.py` 28, ID/format co-change 15. Read governance, evidence subprocess and paging. |
| K3 | A | 21 | `changes.py` 4, paired check 3. Read boundary, plan, context, extension and Git paths. |
| K4 | S | 60 | handoff and scaffold 8 each. Read governance retirement, new slug, policy and acceptance. |
| K5 | Agt | 46 | workspace 9, paired handoff 5. Read shared, rule cache, marker checks, workflow handoff and records. |
| K6 | remaining K | 52 | `affected_tests.py` 38, `sync.py` 35, `_lib.sh` paired 11. Read viewer APIs, core files, distribution, search and scripts. |

| Groups K1–6 | Result |
| --- | --- |
| 1 Where to look first | clean for the recorded churn, size and co-change probes |
| 1 Code, AI slop | gap for semantic and dynamic reachability outside focused reads and reverse environment matching. K5 #1, K3 #10. |
| 1 Guidance | N/A, out of scope |
| 2 Guards | gap for dynamic registrations outside inspected paths. K5 #1. No speculative public removal. |
| 3 Consolidation, 4 Reduction grounds | checked 1, K3 #10 on duplication. No other reduction survived. |
| 5 Preservation evidence | checked 1, K3 #10 proof below. Other batches N/A. |

Cross-review compared optional and required revision failures, marker selection, pagination and acceptance
authority. Dropped 16 grouped leads. Three shared scan matches were intentional (core vs transaction
fsync to avoid widening a published API, separate Markdown regex with parity tests, empty Click groups).
K1 dropped page limits and deliberate alias diagnostics. K2 dropped blank predicates and ID fixes versus validation.
K3 dropped a boundary overlap comparison. K4 dropped old/new slug and preflight/acceptance pairs.
K5 dropped marker defaults, validation loops and temporally distinct anchor checks. K6 dropped cross-language
grammar and script checksums. One further K6 comparison, `V/api/{milestones.ts:4,artifacts.ts:25}`, had different
input policies for discovery and previews, with no evidence that a single stricter policy was intended.
No P3.

## Document lookup performance

One host batch P covered `D/cli/{choices,batch}.py`, `D/usecases/choices.py`, `D/repositories/{choices,index,memo}.py`,
`D/models/choices.py` and `D/services/choices.py`. The target was repeated selection over one document snapshot.
Remote services, model ranking, viewer HTTP and unrelated Git projections were outside the measured target.
There was no second batch to compare.

A parent loop used `time.perf_counter` around each complete subprocess in the root, same machine as the tests,
`PYTHONDONTWRITEBYTECODE=1`, `.venv/bin/python -B -c <driver> <variant>`. No hyperfine was installed.
The driver imported the distribution CLI, Click runner, choices and index modules in every variant and used
`read_only_index()`. The real CLI was invoked in each fresh child through `CliRunner.invoke` with the vector
`["docs","choices","--batch",json.dumps([{"owner":o} for o in owners]),"--format","json"]`.
Owners in order were `CAP-DOCS-document-lookup`, `CAP-DLV-delivery-workflows`, `CAP-DOCS-document-model`,
`CAP-GOV-spec-rules`, `CAP-DLV-proposal-planning` and `CAP-DLV-human-interaction`.

The driver checked stdout and stderr byte lengths and digests. The parent required successful exit and stable
digests per variant. Module locations pointed to H. One audit observed one Git subprocess. Each block ran
import-only, `snapshot(Path.cwd())`, unchanged batch, exploratory reuse and memo-off, in order.
One full warm-up block was discarded, then five interleaved blocks ran without an edit task or test.
One-minute load fell from 4.70 to 3.56 (five-minute 7.01 to 6.51, fifteen-minute 7.55 to 7.35).
No measured run failed or differed. An earlier untimed audit deliberately stopped at child process creation
and was repeated with observation only.

| Warm variant, five each | Median ms | Minimum ms | Range ms | Range excluding slowest ms |
| --- | ---: | ---: | --- | ---: |
| Import only | 106.57 | 102.57 | 102.57–110.81 | 7.49 |
| Import and index snapshot | 445.47 | 423.40 | 423.40–491.57 | 31.37 |
| Unchanged batch | 1129.18 | 1113.93 | 1113.93–1136.56 | 18.95 |
| Within-batch reuse probe | 644.39 | 618.99 | 618.99–666.33 | 42.74 |
| Parse memo disabled in memory | 2279.38 | 2194.95 | 2194.95–2369.72 | 138.44 |

All three batch variants produced 51,655 bytes, SHA-256 prefix `08995af009f3f711`, empty stderr and exit 0.
The in-memory probe reused successful source conversions and non-source classifications by path solely within
one immutable input snapshot, with separate copies for typed invariant targets before reader mutation.
Memo-off returned no memo from `ParseMemo.open`. The measured gap was **484.79 ms** against a 42.74 ms noise
floor. Import 106.57, incremental snapshot 338.90, repeated work 484.79 and remaining 198.92 ms account for
the observed median by subtraction. The remainder includes first analysis, selection, CLI handling and rendering.
No individual saving is attributed to it. Reuse could save roughly 43% **on this input**. This estimate is for an
experiment, with no production implementation or general speed guarantee.

| Group | Result |
| --- | --- |
| 1 Measurement | gap, #2. Persistent cache cold reset would modify the checkout. Memo-off is separate. Whole-tree RSS unavailable, so no peak-memory claim. |
| 2 Attribution | checked 1, #2. Separate source counts, child audit, GC observation (1,050 collected objects), unprofiled component runs and startup control. |
| 3 Candidates | checked 1, #2. 4,578 calls over 763 paths, 720 constructed sources over 120 unique paths. Snapshot was already shared. |
| 4 Guards, 5 Classification, 6 Evidence | checked 1, #2. Preserve order and diagnostics, no persistent cache or failed-call reuse, future proof below. |

No external database query, timeout or HTTP validator was involved. One dropped lead, repeated physical file
reads for each owner, was contradicted by the single capture. No P3.

## Tests and baseline

Assumptions from the prior run were fast affected-test feedback, no separate resource cap, and tolerance for
nightly discovery of failures exclusive to the full suite. They did not change policy. The native contract is in
`AGENTS.md`, `pyproject.toml`, `scripts/{module.sh:89–164,affected_tests.py:1109–1162,1292–1309,check_test_environment.py}`,
`docs/reference/development/{setup,ci-cd}.md` and `.github/workflows/ci.yml`. Local work keeps
`just lint-check`, `just check` and `just test-affected` (including automatic full fallback), applicable viewer
checks, necessary E2E and integrated checks. The default selection reports deferred E2E. The `--tier e2e` and
`--tier all` selections add the relevant boundaries. See the CI guide for platform-specific triggers.

**T** means paths in L under `tests/` or containing `.test.`. Suite ownership and focused reads follow.
Counts include support files. The denominator of the last column of numbers is 264 baseline files.

| Batch | Assigned set in T | Paths | Ran | Focused reads |
| --- | --- | ---: | ---: | --- |
| T1 | Docs, `features/documents/` | 60 | 57 | `test_{choices,index,graph_engine,graph_changes,graph_extra,search_many,memo_index,multi_query}.py` |
| T2 | remaining Docs | 68 | 53 | `test_distribution.py`, rule tests for document references and ID conventions, conftest |
| T3 | Dev, `/features/` | 71 | 59 | `test_{worker_inspect,ownership,active_work,collection,proposal_scaffold}.py`, context fixtures |
| T4 | remaining Dev | 76 | 56 | `test_{wave_dispatch_guidance,shared_backlog}.py`, conftest |
| T5 | Agt | 24 | 16 | shared map, marker, config and branch rule tests |
| T6 | remaining T | 63 | 23 | milestone, archive parity, receipt, task approach and TLC fetch tests, Dist fixtures |

**Test baseline** ran once on H in the root, Darwin arm64 macOS 15.7, Python 3.12.8, pytest 9.1.1,
xdist 3.8.0 (automatic, cap 8, worksteal), pytest-cov 7.1.0. No random-order plugin. The exact selection is
the `test_*.py` paths in T outside E2E, extensions and invariant models, minus the following resource exclusions
relative to the same T roots. This records the file selection independently of future changes to discovery.

```text
T6 bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py
T6 bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py
T6 bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py
T6 bundles/devkit-essential/tests/integration/bundles/essential/test_one_sync_upgrade.py
T6 packages/devkit-dist/tests/integration/features/distribution/test_wheel_closure.py
T6 tools/devkit-dev/tests/integration/test_architecture.py
T6 tools/devkit-dev/tests/integration/test_bundle_citations.py
T6 tools/devkit-dev/tests/integration/test_fetch_tlc_script.py
T6 tools/devkit-dev/tests/integration/test_handbook_script.py
T6 tools/devkit-dev/tests/integration/test_viewer_archive_parity.py
T5 packages/devkit-agt/tests/integration/features/workflow/test_library.py
T5 packages/devkit-agt/tests/integration/features/workflow/test_unit_safety.py
T5 packages/devkit-agt/tests/integration/package/test_agent_output_contract.py
T5 packages/devkit-agt/tests/integration/package/test_module_script.py
T5 packages/devkit-agt/tests/integration/package/test_selective_releases.py
T4 packages/devkit-development/tests/integration/bundles/spec/test_post_handoff_guidance.py
T4 packages/devkit-development/tests/integration/package/test_documented_codes.py
T3 packages/devkit-development/tests/integration/features/delivery/test_handoff_commit.py
T3 packages/devkit-development/tests/integration/features/scope/test_collection.py
T2 packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/test_knowledge_id_convention.py
T2 packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_knowledge_spec_format.py
T2 packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py
T2 packages/devkit-docs/tests/integration/features/remarks/test_add.py
```

`PYTHONDONTWRITEBYTECODE=1 UV_OFFLINE=1 PIP_NO_INDEX=1 GIT_TERMINAL_PROMPT=0 DEVKIT_RUN_MODE=raw`
with `just test all <selected paths in diff order> --durations=0 -rxXs -p no:cacheprovider --tb=short -q`.
Preflight and the `distsupport.global_home` plugin isolated user configuration. Fixtures used temporary workspaces,
local Git and test doubles. Exit 0 in 69.02 s wall, 67.97 s native. **5,382 passed, one skipped, zero failed**.
`test_builtin_selection.py:364` needs a distribution without devkit-agt. No failure IDs, xpasses or xfails.
No second competing suite. The nonzero rounded phase sums across workers were 73.06 s setup, 421.97 s call,
0.06 s teardown. These overlap and cannot be added to get host wait.

By file, setup leaders were `test_worker_inspect` 10.69 s, `test_distribution` 8.72 s, `test_ownership` 4.47 s,
`test_active_work` 4.31 s and context `test_check` 3.80 s. These are fixture-group indicators.
The five `atlas` cases at `test_distribution.py:165–219` change Git state and need independent roots, as do
worker `repo` cases at `test_worker_inspect.py:43–59`. Sharing mutable state would compromise isolation.
The longest calls tested installation round trips (7.36 s), cross-namespace graph handles (3.96 s), scope
receipts (3.51 s), preset removal and restoration (2.54 and 2.49 s) and recovery (2.44 s). Keep these
distinct boundaries. No speed claim or scheduler change.

| Groups for T1–6 | Result and evidence |
| --- | --- |
| 1 Native contract, 4 Execution and ownership | clean for command mapping above. No new grouping. Actual hosted runs outside scope. |
| 2 Resource inspection | clean for executed files. Gap for remaining paths in T due to services, sockets, package builds, mutable paths, supporting files or uncertain resource boundaries. |
| 3 Timing and markers | gap for unrun cases and per-fixture times. Blame found 5 skipif, 4 inline skips (Oct–Dec 2026, all reasoned), no focus or xfail. Parallel run already active. |
| 5 Findings | gap for unreviewed individual assertions. 3,263 Python test definitions scanned, 111 with `assert all`, 14 possible indirect assertions, 3 sleep and 3 mock-call signals. T1 #3–4, T2 #11, T3 #5, T5 #6. |
| 6 Pytest | clean for baseline configuration, worker isolation review and installed plugins. No serial comparison needed without a scheduler proposal. |

Cross-review confirmed five test findings. The separate map coverage gap belongs to #1. A serial
`pytest.main` replay on the five named test functions (including three parameters for #3) with the isolation
plugin, no cache provider and a read-only return observer passed all seven cases in 2.01 s. It captured the
actual outcomes below. The failing alternatives are counterexamples from reading the assertions.
No source mutation, weakening or skip changes were used.

Dropped 9 grouped leads. The graph wait checks child cleanup, collection polls on state, Git fixtures require
isolation, round trips and sync receipts prove separate boundaries, the graph handles need replay, viewer paths
have independent fixed cases and counts (`V/api/milestones.test.ts:96–120,169–176`), role artifacts have
indirect ID rule tests, and a missing direct `strict_json` name establishes no broken caller. Six-month
filename matching found 9 touches for `role_artifacts.py` and 2 for `strict_json.py`. Coverage of relaxed constants
remains unmeasured. No P3.

**not_run** covers unrestricted `just test`, full and affected fallback runs with unknown resources, environment
rebuilding `just test-dist`, `just smoke`, viewer install/lint/check/test and generated builds, collected
`docs evidence`, model fetching/checking, sync, and cache-writing lint, type and rule commands. Only the
targeted selection and read-only checks above and below ran. Manual, release and scheduled CI are documented,
with no run counted here. Browser, consumer, native storage and full cross-platform behavior remain unverified.

## Documentation drift

The 492 assigned paths were `.md` or `.md.jinja` in L outside tests, completed specs, archives, materials,
changelogs and release handbooks. Historical and superseded decisions were context only. Accepted decisions
served as intent evidence. Current statements were compared to implementation and tests, allowing summaries
to omit details and planned direction to remain aspirational.

| Batch | Assignment | Paths | Detailed comparisons |
| --- | --- | ---: | --- |
| D0 | remaining paths including root, guides, R, work READMEs and library/extension READMEs | 38 | AGENTS, README, setup, CI, install and bundle advice, R docs, viewer, search, workflow, shared, adaptive, worktree and spec |
| D1 | behavior documents/search plus `UC-keep-the-living-spec-consistent` | 11 | lookup, model, search, choices and `UC-find-the-right-documents` |
| D2 | behavior delivery | 35 | proposal acceptance, policy, workflows and Adaptive routing |
| D3 | other behavior | 33 | viewer status, shared code, global scope and rule options |
| D4 | direction and system | 167 | components, delivery policy, deployment and context verification |
| D5 | Dev and `bundles/devkit-essential` | 134 | context, approval, task selection, verification tiers, orchestration, branches and backlogs |
| D6 | remaining packages, tools and bundles | 74 | harness consumption, built-in rule guides, package READMEs, templates and catalog guidance |

The installed CLI's ordinary `rules check` can flush file facts. The host invoked its underlying
`RunProjectRulesUseCase.execute` on all targets with `dry_run=True`, `fix=False`, `facts_enabled=False`,
a non-writing index and write guard. The initial guard blocked opening the null device. Allowing that device
let 28 active rules, including `RULE-markdown-link` and `RULE-cli-contract`, finish with zero violations,
errors or omissions. This covers only supported target syntax, excluding prose arguments and unrendered
template claims. All 205 selected current IDs resolved uniquely to their paths. Each
`docs refs <ID> --direction out --limit 0 --format json` exited 0 against the read-only index.
The index held 2,458 documents with zero load problems.

| Groups D0–6 | Result |
| --- | --- |
| 1 Scope | clean, assignments above, ten superseded documents excluded from current-ID checks |
| 2 Repository checks | gap, D1 #7, D6 #8–9. Option defaults, labels, fences, configuration, command forms and behavior were sampled beyond the automated checks. |
| 3 Bundle checks | ID resolution and outgoing lookup clean. Gap for complete semantic matching of 1,320 capability rules, every planned marker and external evidence collection. No missing test alone counted as drift. |
| 4 Which side changes | checked 3, D1 #7, D6 #8–9. Other batches N/A. No accepted decision edits. |

Cross-review confirmed three discrepancies. The direct selection question is already #1.
Dropped four leads. Graph and list limits intentionally differ, task choice and acceptance are separate,
the docs bundle selects automatically and new-start branch protection is explicitly local.
Other spot checks matched the viewer port 8765, function limit 1000, workspace flags, opt-in dispatch,
SDD default and explicit acceptance options. No P3.

## Verified findings and proposed dispositions

Each number refers to the user-facing decision round. Paths and line numbers are at H. Proposed actions below
are evidence for the decision, with no edits applied. Proof requirements are prospective.

### 1. P1 · Cleanup · Shared symbol eligibility

**Behavior change or fix.** `G/features/shared/repositories/source.py:3–4,49–62` accepts a configured file
by suffix alone. Directory discovery and `G/bundles/harness/bundle/rules/shared_marker/rule.py:54–60`
use `G/features/rules/repositories/workspace/cache.py:382–420`. An ignored source or pinned copy can
therefore add a marker to the map when named individually, despite being absent from normal discovery.
Align file eligibility in `source.py` and extend `Agt/tests/integration/features/shared/test_map.py:227–235`.
Previously visible excluded markers would disappear. Keep eligible names, internal link deduplication,
visibility filters and missing-path reporting. Compare direct vs parent selection on ordinary, ignored,
pinned, dependency and linked files, including the map counts and rule results. Test the changed behavior
against H with isolated fixtures. No live external paths were read for the comparison.

### 2. P1 · Performance · Repeated declarations in a batch

**Change, behavior preserved.** `D/usecases/choices.py:103–129` captures once but repeats conversion for
each request. `D/repositories/choices.py:55–88` calls `D/models/choices.py:157–183` to scan the same lines.
The measured excess was 600 source constructions in the six-owner input above. Share analysis within one
snapshot in `D/usecases/choices.py` and isolate mutable request state in `D/services/choices.py:89–136`.
A reader appends diagnostics, applicability and links. Sharing a mutated reader would contaminate later answers.
Keep filters, namespace visibility, path issues and warnings per request. Key reuse by the complete snapshot,
path, text and indexed declaration identity. Never store failed reads or failed parses.

Proof requires fresh old and new processes, identical corpus and inputs, one discarded warm-up and five or more
interleaved successful repetitions per variant, stable output digests, load, median, minimum, range and noise
floor as above. Compare stdout, stderr, exit codes, ordering, file bytes, failure positions and request counts.
Include repeated and reordered owners, mixed modes, namespaces and pages, empty, invalid, malformed and unclosed
declarations, repeated failures, typed links, case, Unicode and relative path variants, links, unreadable,
disappearing files and directories, and memo off, cold, warm and old-format states in isolated copies.
Compare each change to its previous checkpoint and all targets to H. Return differences or savings below noise
for decision unless another agreed metric improves.

### 3–6 and 11. Tests

These are assertion defects. The tested product produced the expected values in the observed cases.
Each proposal changes only its named test. The four P1 tests can pass with the behavior under review removed.
The P2 case still checks the edit itself.

| # | Priority and test site | Wrong result accepted | Proposed assertion and evidence |
| --- | --- | --- | --- |
| 3 | P1 `Docs/tests/integration/features/documents/test_choices.py:1404–1419` | `all` accepts empty `show` invariants while `choices` runs separately | Require exactly the fixture stem and `INV-right`, in order, both unresolved, for all three parameters. `Docs/src/devkit_docs/features/evidence/usecases/show.py:318–330` retains these IDs. |
| 4 | P1 `Docs/tests/integration/features/documents/test_index.py:92–96` | Empty or partial index passes the mixed-case completion check | Match the historical map for both `SPEC-done` and `PLAN-done` as observed. Compare lines 74–90 and `D/repositories/index.py:363–372`. |
| 5 | P1 `Dev/tests/integration/features/proposals/test_proposal_scaffold.py:295–297` | A silent no-op after encountering the malformed spec passes | Check `PROP-fresh`, `docs/work/proposals/PROP-fresh/proposal.md`, its written identity and unchanged broken spec. `S/features/proposals/usecases/scaffold.py:625–651` promises creation. |
| 6 | P1 `G/bundles/harness/bundle/rules/shared_marker/tests/test_rule.py:142–145` | Skipping both linked names yields the expected zero warnings | Keep the negative case. Add one independent duplicate and require exactly the original and independent file in placement diagnostics. `shared_marker/rule.py:143–165` compares distinct places. The observed original was `libs/a.py`. |
| 11 | P2 `Docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py:786–806` | Both remaining problems can vanish after a correct edit | Require exactly missing `CAP-A-missing` and ambiguous `CAP-A-shared`, both unfixable, while retaining byte and targeting assertions. Both were observed, matching `features/governance/usecases/document_reference.py:110–119,667–705`. |

Proposed disposition for 3–6 and 11 is **Behavior change or fix** for the test verdict only. For each, demonstrate
the counterexample is rejected and intended behavior passes. Record the same node IDs and outcomes as the baseline,
allowing only agreed differences. Run each touched test alone and in randomized order where supported, comparing
skips, cleanup, before/after wall time and slowest phases. No flake remedy is proposed.

### 7–9. P1 · Documentation drift

Proposed disposition for each is **Change, behavior preserved**. Each changes the indicated guidance only.
Recheck affected links, citations, required arguments, labels, examples, configuration and defaults and reread
each changed line against its counterpart. Run the relevant tests for any separately approved code change.

| # | Label and site | Expected and observed | Intent and correction |
| --- | --- | --- | --- |
| 7 | CONFLICT, deterministic. `docs/behavior/usecases/documents/UC-find-the-right-documents.md:131–134` | The blanket no-write guarantee conflicts with ordinary lookup storing changed derived entries. It can mislead callers requiring a clean filesystem. | `D/usecases/browse.py:334–337`, `D/repositories/index.py:314,347–348` and `memo.py:573–585` implement `CAP-DOCS-document-model` rule `memo-writes` at 589–591. `test_memo_index.py:121–136,588–634` distinguishes scopes. Clarify the source guarantee, conditional memo writes and non-writing exceptions in the UC. |
| 8 | MISSING, deterministic for linked checkouts. `G/bundles/harness/bundle/instructions/harness-consumption.md:20–21` | The suggested `.git/devkit.config` path works in a normal clone. One of two registered checkouts here has a file at `.git`. A user following the instruction there cannot locate the override. | `G/features/gate/repositories/config.py:113–122`, `Agt/tests/integration/features/gate/test_local_config.py:1` and `CAP-GATE-commit-gates:270` establish `<common-git-dir>/devkit.config` shared across worktrees. Name that location in the instruction. |
| 9 | CONFLICT, deterministic. `G/features/rules/services/builtins/file_length/guide.md:48,65–66` | The guide suggests omitting a path key disables a budget. With `max_bytes=400` in the override, `SettingsResolver.for_file` returned inherited 600 with a global value and None without it. A qualifying file could therefore exceed the expected cap. | `G/features/rules/models/settings.py:297–301`, `file_length/rule.py:68–79` and `Agt/tests/unit/features/rules/engine/test_settings.py:108–118` establish inheritance. State global omission defaults to disabled and path omission inherits. TOML has no null reset. |

### 10. P2 · Cleanup · Adaptive Git helpers

**Change, behavior preserved.** `A/features/context/repositories/git.py:13–28` duplicates the full revision
check in `A/utils/git.py:11,25–35` and the ancestry decision in `libs/devkit-core/src/devkit_core/core/git.py:261–275`.
A new Git return code or ID format currently needs two interpretations updated. Ground 2, duplicated behavior.
Keep optional resolution at the common Adaptive utility layer, retain required `revision` and the context
optional return, and use the existing core ancestry function in `A/features/context/services/staleness.py:8,23–38`.
The public required resolver explicitly excludes optional use. Share the lower-level check, keeping the two
failure contracts separate. Estimated net reduction about 8–12 lines across those three Adaptive files.

Qualified `git grep` found only staleness importing the context repository, with HEAD and Source inputs.
`features/boundary/repositories/git.py:31` and `features/plan/usecases/plan.py:174` still require a commit.
`features/boundary/services/audit.py:33` already uses core ancestry. Agt integration, workflow, worktree and
spec worker consumers already use the core owner or its workflow adapter. Searches of tests, string references,
configuration, CLI registrations, scripts, docs and CI found no dynamic context ancestry caller. Public wrappers
outside Adaptive remain unchanged. `git log -S` dates the core owner to `1b20aec79` (Oct 27), the context copy
to `299d41f63` (Dec 10) and the current utility resolver to `869ca7499` (Dec 12). The context resolver came first.

Preserve `rev-parse --verify --quiet --end-of-options`, commit peeling, statuses 0/1/128, bare lowercase
40/64-character IDs and decoding. Missing input stays `None` in context and `RevisionUnresolved` for required
callers. Ancestry exit 1 stays false and other errors propagate. Compare an extracted H and the candidate on
the same counted corpus including full and abbreviated IDs, tags, empty, invalid, leading caret, unborn HEAD,
equal, ancestor and divergent histories, malformed replies and Git failures. Record caller characterization
where absent, static and dynamic searches, removed regex/import reach, no new unresolved imports and before/after
lint, types, affected, context, boundary, plan and core Git tests. No configured dead-code count is available.

## Decision record and checkout

| Disposition | Decided | Accepted findings |
| --- | ---: | --- |
| Change, behavior preserved | 5 | 2, 7, 8, 9, 10 |
| Behavior change or fix | 6 | 1, 3, 4, 5, 6, 11 |
| Contract change | 0 | none |
| Defer | 0 | none |
| Keep | 0 | none |
| Pending | 0 | none |

There is no P3 entry. Such observations require no decision and can become stale when code changes.
Proposed destinations if pursued are shared-map discovery (#1), document lookup (#2–4, #7), proposal
scaffolding (#5), marker placement (#6), gate instructions (#8), file-length guidance (#9), Adaptive Git
utilities (#10) and reference diagnostics (#11). The all-namespace current lists returned zero feedback and
zero proposals. The only visible milestone was the open-source agent dispatch effort, outside scope. The earlier same-session
open issue and PR search returned no matches. Remote state was not refreshed during this local review.
No follow-up records were created.

Reconciliation matched all 3,229 diff rows, all batches returned and no duplicate assignment remained within
an area. Presentation and exit comparisons found H unchanged, no pre-existing dirty content and no stale sites.
The host verified and removed its private plan and empty directory. The only checkout difference from intake
was this untracked report. The index and tracked working files were unchanged.
