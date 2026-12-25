---
id: MAT-graph-cli-code-sweep
title: Code sweep of the changes since v0.2.0, focused on the document graph CLI
summary: "31 verified findings (4 P1, 27 P2) with decisions and required proof. The sweep changed no code."
created_at: 2026-12-22
---

# [MAT-graph-cli-code-sweep] Code sweep of the changes since v0.2.0, focused on the document graph CLI

Outcome: `decided`. The user decided all 31 presented findings and none is pending. No finding is applied.

| Priority | Verified findings |
| --- | ---: |
| P1 | 4 |
| P2 | 27 |
| P3 (counted, not presented) | 67 |

A zero in any row or area of this report covers only the paths listed for it.

## 1. Intake

- Run: `code-sweep`, 2026-12-22, repository `devkit`, HEAD `fa4f73a2f6b2f9ad8eb1dbf2a81a3614e38e08cf`, clean worktree.
- Request: review the modules that changed most since `v0.2.0`, use subagents, and look closely at compressing the
  `docs graph` CLI.
- Areas: CLI surface, cleanup (code and guidance), performance, tests, docs drift.
- Scope: files changed in `v0.2.0..HEAD` (430 paths after exclusions) and their direct callers.
- Test aims: fast local runs through `just test-affected`. A failure that only the full run finds may surface in the
  nightly run. No time or memory budget was given.

| Exclusion | Reason |
| --- | --- |
| `extensions/devkit-dispatch` and its documents | The user excluded it as an idle alpha |
| MCP surface | The repository holds no MCP server |
| Docs compress and docs split | Recommended out at intake because `SPEC-docs-compress-sweep` covered them, and accepted |
| `extensions/devkit-viewer/src/devkit_viewer/static/` | Committed build output. Only the file list was checked |
| `specs/`, `docs/materials/`, `docs/_archive/` | Point-in-time records, used as evidence only |

Prior decisions read: `SPEC-pre-release-sweep`, `SPEC-code-cleanup`, `SPEC-viewer-reduction`, `SPEC-test-sweep`,
`SPEC-docs-drift-sweep` and `SPEC-docs-compress-sweep`. Open feedback held two unrelated items and no finding matched.

## 2. Baseline

| Command | Result |
| --- | --- |
| `just test all <in-scope modules> --durations=0 -rxXs -p no:cacheprovider` | 7,078 passed, 14 skipped, 0 failed, 215.19 s wall, 8 workers |
| `npm --prefix extensions/devkit-viewer/frontend test -- --run` | 257 passed in 24 files, 8.54 s |

The 14 skips depend on the environment: 13 need an installation without `devkit-agt` and one needs a file system that
accepts non-UTF-8 names. The run accumulated about 1,266 s of test time.

## 3. Coverage

Finders were read-only `scout` subagents. One `reviewer` subagent compared the batches of each multi-batch area.
The main agent reopened the cited lines of the presented findings and ran every measurement and reproduction.

| Area | Batch | Read scope |
| --- | --- | --- |
| CLI | C1 | `devkit docs` group: CLI, use cases, services, contracts, consumers |
| CLI | C2 | Every other `devkit` command: help tree of 105 nodes, options changed since `v0.2.0` |
| Cleanup | K1 | `packages/devkit-docs/src`: the graph modules, `index.py`, `browse.py`, UX readers |
| Cleanup | K2 | Changed Python in `devkit-spec`, `devkit-dist`, `devkit-agt`, `libs/`, `tools/`, `scripts/releases/pending.json` |
| Cleanup | K3 | `extensions/devkit-viewer`: frontend sources and the browse feature |
| Cleanup | K4 | Guidance of `devkit-essential` and `devkit-adaptive` |
| Cleanup | K5 | Guidance of the `spec`, `docs` and `devkit` bundles and the root `AGENTS.md` |
| Performance | main | `docs graph` commands, one batch |
| Tests | T1 | `packages/devkit-docs/tests`, runner scripts, workflows |
| Tests | T2 | Changed tests of the other in-scope packages and the viewer frontend |
| Docs drift | D1 | Document and graph capabilities, designs, references |
| Docs drift | D2 | Delivery, distribution, architecture, use cases, install guides, READMEs |

Results per checklist group. Numbers in brackets are the findings of section 5.

| Area | Group | Result |
| --- | --- | --- |
| CLI | Locate the surface | gap: shell completion scripts and aliases were not checked |
| CLI | Review questions | checked 9 [1, 2, 5, 6, 7, 8, 9, 10, 31]; gap: light pass over `workflow envelope`, `adaptive boundary`, `bundle`, `integration` |
| CLI | Usage evidence | gap: no call logs exist, so ratings rest on static references |
| CLI | Rating | checked: 97 High, 30 merge or removal candidates, 27 kept by an evidence class |
| Cleanup | Where to look first | gap: churn ranking was not run for `devkit-docs` |
| Cleanup | Code | checked 10 [10 to 19]; gap: some viewer Python and frontend `references.ts` unread |
| Cleanup | AI slop | clean in the Python scope; gap: two pattern searches were not run on the viewer |
| Cleanup | Guidance | checked 6 [4, 9, 20, 21, 22, 23]; gap: `spec-sync`, `backlog`, `envelope`, `direction-axes`, `proposals-catalog` read but not compared |
| Performance | Protocol, attribution, candidates | checked 1 [2]; gap: peak memory was not measured |
| Tests | Native contract | checked 2 [25, 26] |
| Tests | Resource inspection | checked for the files read; gap: the Git helper of `spec_support` |
| Tests | Timing baseline and markers | gap: no reruns, random order or serial comparison |
| Tests | Groups, findings, pytest | checked 3 [24, 27, 28]; gap: `test_worker_inspect.py` and part of the guidance tests |
| Docs drift | Scope and repository checks | checked 4 [3, 29, 30, 31] |
| Docs drift | Bundle checks | gap: five delivery rules were compared as text only, listed below |
| Docs drift | Which side changes | applied to each drift finding |

Delivery rules not traced to code: archived milestone reads in `CAP-DLV-backlog-and-milestones`, the support snapshot in
`CAP-DLV-delivery-roles`, rule 36 of `CAP-DLV-delivery-workflows`, the CI deletion commit in `CAP-GOV-spec-rules` and
step behavior in `UC-advance-an-idea`.

Cross-batch comparison ran for CLI, cleanup, tests and docs drift. Performance had one batch. No evidence went stale.

| Area | P3 count |
| --- | ---: |
| CLI | 6 |
| Cleanup | 37 |
| Tests | 20 |
| Docs drift | 4 |

Verification and cross-batch review dropped 24 raised candidates.

- CLI (5): aligning namespace and limit defaults, one input channel for task approach, approvals shown by several commands,
  merging `proposal handoff` with `accept-plan`, commands hidden from help. Contracts or documents state each choice.
- Cleanup (15): project against task approach, continuation evidence origins, task-kind validators, policy authority checks,
  automatic acceptance path, accepted-record predicates, slug availability, plain handoff authority, the PADR body shim,
  task evidence in role files, reviewer reproduction, query pruning, process helpers, `ls-tree` parsing, TOML at a commit.
  They were deliberate, unmeasured, unproven or outside the revision range.
- Tests (3): baseline-only tests (part of finding 2), depth against limit coverage, a `stop` token check.
- Docs drift (1): the depth promise, handled as finding 1.

## 4. Measurements

Machine: macOS 15 on arm64, 14 cores, 24 GB, load 4.7 to 6.8. The input was a clone with 2,223 documents and 19,793 edges.
Each variant had one warm-up and five or six interleaved runs. Every variant returned one output digest.

| Operation | State | Median ms |
| --- | --- | ---: |
| `docs graph schema` | warm | 121 |
| `docs graph paths ID --direction in` | warm | 382 |
| `docs graph paths ID --direction in` | cold | 1,365 |
| `docs graph query` | warm | 750 |
| `docs graph changes`, saved baseline, one edited document | warm | 1,226 (floor 140) |
| `docs graph changes`, no baseline, one edited document | warm | 1,165 (floor 100) |
| `docs graph changes --check` | no parse memo | 2,433 |
| `docs graph changes` | no parse memo | 1,991 |

In process, loading the baseline took 187 ms and projecting HEAD again took 75 ms. The incremental projection took 7 ms
against 74 ms for a full one. The baseline file held 9,776,692 bytes. The difference with a baseline is below the noise
floor, so it counts as no measurable change.

Output for `CAP-DOCS-document-lookup --direction in` was 11,343 bytes at 50 hops and 19,857 bytes for all 85 hops. The
85 hops come from 35 documents. An estimate with 16-character handles and one line per source and relation gives 11,368
bytes for all 85.

## 5. Findings and decisions

Every decision below was made by the user on 2026-12-22, in the reply "ㅇㅋ 추천대로 진행해줘" to the decision round. The
user accepted each recommendation, including option B for finding 2. All evidence is at `fa4f73a2f`.

Path prefixes: `D/` is `packages/devkit-docs/src/devkit_docs/features/documents/`, `S/` is
`packages/devkit-spec/src/devkit_spec/features/`, `V/` is `extensions/devkit-viewer/frontend/src/`, `A/` is
`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`.

`docs graph` is absent from `v0.2.1` and every other tag. Findings 1, 2, 5 and 6 therefore break no released version.
Consumers pinned to a Git revision are unknown.

### P1

**1. `graph paths` cuts its result and offers no continuation** (`D/services/graph.py:118-149`, `D/usecases/graph.py:199-202`)

- Evidence: 9 of 63 capabilities are truncated at the default limit. `CAP-DOCS-document-model` with
  `--history --limit 500` returns 51 source documents, while `docs refs` returns 276. On such documents `--depth 3`
  equals `--depth 1`. `docs/development/reference/docs.md:61` promises parity with `refs`.
- Decision: behavior change. Page ordinary paths with `--offset`, `[PAGE]` and `[NEXT_CMD]`. Report hidden historical
  documents as `docs list` does. Correct the truncation advice at `docs.md:63`.
- Proof: a test that pages every direct citation of a hub document and compares the sources with `refs`. A unit case where
  first hops fill the limit at depth 2.
- Contracts: `CAP-DOCS-document-lookup` rules `bounded-traversal`, `directed-paths` and `oversized-hop`.

**2. The saved baseline, incremental projection and `--check` cost more than they give** (`D/usecases/graph_changes.py:82-110`, `D/repositories/graph_cache.py`, `D/repositories/graph_projection.py:48-85`)

- Evidence: section 4. `--check` compares the incremental result with a clean build, so it tests devkit and not the
  consumer's documents. `gate.md:99` and `INSTALL_GUIDE.md:230` recommend it as a commit check.
- Decision: contract change, option B. Remove `--refresh`, the cache, the incremental path and `--check`.
- No longer accepted: `graph changes --refresh` and `graph changes --check`. Replacement: `graph changes`.
- Proof: both options exit 2. Output of `graph changes` is byte-identical before and after on clean, edited, staged and
  unborn inputs. Tests for changed inputs, unreadable snapshots and no writes on read survive on the default command.
- Supersede in a new decision: `ADR-document-graph-refresh`. Update `DESIGN-document-graph-refresh`, the rules
  `read-isolation`, `projection-check` and projection disagreement in `CAP-DOCS-document-lookup`, the baseline and snapshot
  equivalence rules in `CAP-DOCS-document-model`, `docs.md`, `gate.md`, `INSTALL_GUIDE.md` and the package README.

**3. Seven documents still defer `essential:skills` to a completed cutover** (`guides/INSTALL_GUIDE.md:291`)

- Other sites: `guides/install/bundle-recommendations.md:46`, `bundles/devkit-essential/README.md:19`,
  `UC-run-a-maintenance-sweep` line 28, `CAP-DIST-agent-projections` line 180, `CAP-DIST-essential-bundle` line 229,
  `CAP-DLV-maintenance-sweep` line 127.
- Evidence: `SPEC-dispatch-package` is `completed`. Its user checklist installs the same skills globally. The symlinks named
  by `ADR-essential-delegation-package` are absent on the user's machine.
- Decision: correct the documents. Replace the wait with a condition the reader can check: a user-global skill of the same
  name can shadow the project copy. The user did not separately confirm the external checklist, and this wording does not
  depend on it.
- Proof: `devkit rules check` on the seven files and a search that finds no remaining wait in current documents.

**4. Resuming a batch sequence can lose its success outcomes** (`A/skills/adaptive-dev/references/batch-sequence.md:41`)

- Evidence: the pointer includes the outcomes. `A/templates/current-context.md:32` and `CAP-DLV-adaptive-development` rule 43
  omit them. The last review must check each outcome.
- Decision: behavior change of the guidance contract. Add the outcomes to both places.
- Proof: extend `test_adaptive_dev_kernel.py` to the template.

### P2: CLI

| # | Finding and site | Decision | Required proof |
| --- | --- | --- | --- |
| 5 | `graph paths` and `detail` text repeats 64-character handles, depth-1 `[PATH]` lines and paths (`D/cli/graph.py:96-140`, `:224-227`) | Contract change: 16-character handles, no depth-1 `[PATH]`, one line per source and relation | A handle from `paths` opens in `detail`. Bytes before and after on the 85-hop sample |
| 6 | `changes --detail` duplicates `graph detail`, and a change handle there gets the wrong remedy (`D/services/graph.py:156-160`) | Contract change: one `graph detail HANDLE` with a tagged change handle | `changes --detail` exits 2. The replacement pages the same occurrences, staged and working |
| 7 | Help and references start with the 2,954-byte `schema` (`D/cli/graph.py:45`, `docs.md:43`, package README line 31) | Preserved: keep the command, lead with `paths` and `refs` | Help and references agree |
| 8 | A filtered seed error does not name the filter (`D/services/graph.py:89-93`, `D/usecases/graph.py:157-161`) | Behavior change: name the cause and print the command | One test per filter |
| 9 | New requests read `config show` (2,991 bytes) before `config task-approach` (118 bytes) returns the same approach (`skills/spec/SKILL.md.jinja:10,18`, `AGENTS.md.jinja:3`, `spec-pointer.md:1`, `A/guidance/adaptive-dev-pointer.md:1`) | Preserved: drop the first read for new requests | Retained-constraint map. Update the pins in `test_task_intake.py` and `test_adaptive_dev.py` |

### P2: code

| # | Finding and site | Decision | Required proof |
| --- | --- | --- | --- |
| 10 | `--task-context` option and check exist twice (`S/policy/cli/commands.py:23-31`, `S/delivery/cli/task_context.py`) | Preserved: one copy in `devkit_spec/adapters/cli.py` | Same help and error on seven commands |
| 11 | Page budgeting, `_encode`, page checks and visibility are repeated (`D/services/{graph,matrix,graph_changes}.py`, `D/usecases/graph.py:109-146`, `D/repositories/graph_projection.py:91-96`) | Preserved: consolidate after finding 2 | Differential output at the byte limit, limit 1 and empty input. Identical handles |
| 12 | `rules check` accepts a citation of an ID declared in a hidden `.x.md`, while `docs resolve` reports it unresolved (`D/repositories/index.py:169,233-236`) | Behavior fix: one membership predicate | Regression test from the reproduction. Membership comparison over the corpus |
| 13 | The deletion-history scan is written twice (`S/governance/services/ownership.py:80-94,134-148`) | Preserved: one private helper. The approval check is deferred, see section 6 | Ownership tests and identical Git arguments |
| 14 | `devkit-spec` and `devkit-docs` import `yaml` without declaring `pyyaml` | Preserved: declare `pyyaml>=6.0.1` in both | Lock refresh and package tests |
| 15 | Feedback statuses are listed three times (`S/proposals/usecases/feedback.py:15`, `S/governance/services/retirement.py:21`, `D/models/kinds.py:308`) | Preserved: derive from the document model | Set equality, handoff and retirement tests |
| 16 | An interrupt during `spec new` leaves a partial bundle (`S/proposals/usecases/specs.py:439`) | Behavior fix: roll back on `BaseException` as `scaffold.py:720` does | A test that interrupts a write |
| 17 | `Member.settled` is always false (`V/api/roadmap.ts:12,50`, `V/features/roadmap/MilestoneItem.svelte:52,110`) | Preserved: remove the field and its branch | Roadmap tests and `svelte-check` |
| 18 | A failed sibling read keeps the previous folder list without an error (`V/SddViewer.svelte:198-203`) | Behavior fix: show the error | A test with a rejected tree read |
| 19 | Link guard in four components, image action in three, file labels in two and their order in a third (`V/features/knowledge/`, `V/features/document/`) | Preserved: share the guard, the action and one ordered list | Existing tests and a modifier-click case |

### P2: guidance

| # | Finding and site | Decision | Required proof |
| --- | --- | --- | --- |
| 20 | `A/AGENTS.md:16` allows no landing after a failed tier, while `tiers.md:41` and `SKILL.md:76` allow a user-authorized base failure | Behavior fix: name the exception | Kernel tests |
| 21 | Four `docs` bundle files link to the devkit repository's `main`, against the authoring standard (`usecase-writing.md:48`, `architecture-writing.md:25` and two seed READMEs) | Behavior change: remove the links | A search that finds none in the bundle |
| 22 | The seed use case README restates `usecase-writing` (`seed/docs/usecases/README.md:26-36`) | Preserved: reduce it to a pointer | Retained-constraint map |
| 23 | `code-sweep` waits for intake answers but supports unattended runs (`skills/code-sweep/SKILL.md:48,17,119`) | Behavior fix: state what an unanswered item becomes | `test_code_sweep.py` |

### P2: tests

| # | Finding and site | Decision | Required proof |
| --- | --- | --- | --- |
| 24 | `adaptive-auto` of the lifecycle matrix repeats what `adaptive-ask` and `sdd-auto` cover (`test_task_lifecycle.py:207`, 33.4 s) | Preserved: three explicit cases | One test ID disappears and the others pass |
| 25 | The graph CLI has only e2e tests, so default `test-affected` selects none after a CLI change | Preserved: move `test_graph_changes.py` and `test_content_matrix.py` to integration | `just test-affected --list` names them. Same assertions |
| 26 | `test-affected` drops selected e2e files silently (`scripts/affected_tests.py:1087`) | Contract change: print the deferred count and the `--tier e2e` command | A CLI-only and a script-only change report a count |
| 27 | A descendant-kill test relies on a 0.4 s sleep (`scope/test_collection.py:455-466`) | Preserved: wait on process state | 20 reruns and a mutation that kills only the leader |
| 28 | One test builds five wheels outside the shared cache (`test_snapshots.py:55-58`, 10.1 s) | Preserved: use `distsupport.wheels.workspace_wheels` | The test passes alone and in `just test-dist` |

### P2: documents

| # | Label, finding and site | Decision | Required proof |
| --- | --- | --- | --- |
| 29 | WRONG: a docstring shows `[tool.spec.proposal_review]`, which the parser refuses (`S/policy/services/config.py:13-14,171`) | Preserved: delete the table | Reread against `CAP-DLV-project-policy` rule 5 |
| 30 | WRONG: the gate reference shows a source layout that does not exist (`docs/development/reference/gate.md:124-130`) | Preserved: point at the current layers | Each named path exists |
| 31 | WRONG: search help names `devkit[search]`, an unrelated PyPI project (`D/cli/search.py:5,58`) | Preserved: name `devkit-docs[search]` | Help output |

Totals per disposition: contract change 4 (2, 5, 6, 26), behavior change or fix 9 (1, 4, 8, 12, 16, 18, 20, 21, 23),
change with behavior preserved 18 (3, 7, 9, 10, 11, 13, 14, 15, 17, 19, 22, 24, 25, 27, 28, 29, 30, 31), pending 0. Finding
13 also defers one part.

## 6. Follow-ups

- Deferred part of finding 13: `ownership.py:159-200` re-implements the plan-accept record checks of
  `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/unit/decisions.py:89-143`. Reason: sharing it needs an
  export from `devkit-agt`, a new feature edge and a decision on the stricter checks. Restart when the decision record
  schema next changes. Proposed destination: a new feedback item. This run created none.
- Order: apply finding 2 before 6 and 11, because it removes code they touch. Apply 1 and 5 together, because both change
  `graph paths` output.

## 7. Close

- Fallbacks: none. `scout`, `reviewer` and the temporary directory were available.
- Two finders ran `docs show` or `docs evidence`, which collect tests with pytest and execute none.
- Cleanup: the private notes were removed. The disposable measurement clone and its benchmark scripts stay in the session's
  temporary storage.
- Checkout: HEAD and tracked files match the intake. This report is the only addition.
