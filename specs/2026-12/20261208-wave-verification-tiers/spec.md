---
id: SPEC-wave-verification-tiers
title: Finer wave splits and tiered verification between waves
summary: Split waves as finely as disjoint write scopes allow, size proposals by waves only, and between waves run fast checks and only the e2e tests the wave added or changed, and allow a handoff to carry pre-declared or recorded failing tests to the next wave, with the final wave fully green.
status: in-progress
created: 2026-12-08
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-spec-bundles, CAP-DLV-proposal-planning, CAP-DLV-delivery-roles]
related_usecases: [UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-wave-verification-tiers] Finer wave splits and tiered verification between waves

## 1. Problem Statement & Motivation

Handed off from proposal PROP-wave-verification-tiers on 2026-12-08.
- **Preserved Materials**: `docs/materials/2026-12/20261208-wave-verification-tiers`
- Target Docs Blueprint: `PROP-wave-verification-tiers-target` (Living Spec targets for this plan and reconcile.md)
- Decision record: `ADR-wave-check-tiers`.

`CAP-DLV-delivery-workflows` (rule "Green wave release") requires the activity orchestrator to run every required
exit on the combined tree, and to hold dependents on any failing check, before it releases the next wave. In
practice the orchestrator ran the Unit's whole declared check set between waves, including affected e2e tests and
the standalone distribution suite. On the first repository-wide runs with concurrent leaves (SPEC-remove-mcp,
SPEC-code-cleanup) the leaves of a wave finished quickly but fan-in took most of the wall time (Host observation,
durations unmeasured). Green at every boundary also forces a plan that is broken by design between steps to merge
waves or add a shim, which the no-shims decision forbids. Leaves were split one per package or layer although
nothing capped the count, and `size` counted independent bundles, anchoring planners to coarse splits.

Agreed direction (user, Planning): between waves run lint, type checks and affected unit and integration tests, plus
only the e2e tests the wave added or changed; run the complete set at the final wave; admit a `red` handoff for
failing tests only, declared before dispatch or recorded outside every later wave; split as finely as disjoint write
scopes allow; size proposals by waves only. The Planning decisions are carried in section 6.

## 2. User Stories

- **US-1**: As an activity orchestrator, I want a fast check tier between waves and the complete set only at the
  final wave, so that fan-in time follows the wave, not the repository.
- **US-2**: As a plan author, I want to declare a test that a wave breaks and a later task clears, so that a
  migration across waves needs neither a shim nor a merged wave.
- **US-3**: As a restarting orchestrator, I want `red` entries in the journal to release and go stale like `green`
  ones, and the final wave to complete only on `green`, so that recovery keeps the delivery guarantee.
- **US-4**: As a planner, I want `size` counted in dependent waves only, so that the estimate does not anchor the
  leaf count.

This changes the goal of `UC-drive-development-to-integration` extension 2a (wave release and resume).

## 3. Non-Goals

1. **Scope Excluded**: integration gates, Host acceptance, the batch test run, CI and final verification at
   `final-report` stay unchanged.
2. **Scope Excluded**: no red handoff for lint, type, rule, sync or generated-output failures, and none on the final
   declared wave.
3. **Scope Excluded**: no relabel sweep of existing proposals' `size`; `ADR-execution-size-screening` stands.
4. **Scope Excluded**: no new command or `test-affected` option for selecting changed e2e files; the bundle stays
   project-neutral and devkit commands appear only as examples.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A red attempt is read and checked
- **Given** a two-wave `tasks.md` whose `## Wave handoffs` holds `### Wave 1 / attempt 1 — red`
- **When** the wave reader parses it and `devkit spec wave check --unit <dir>` runs
- **Then** the entry's status is `red` and the check prints `[WAVE_CHECK: valid]` with exit code 0

### [AC-02] A red attempt on the final declared wave is refused
- **Given** a `tasks.md` whose handoffs hold `### Wave N / attempt 1 — red` for its last declared wave `N` (a one-wave
  graph included)
- **When** `devkit spec wave check --unit <dir>` runs
- **Then** it fails with `SPEC_WAVE_GRAPH_INVALID` and exit code 1

### [AC-03] Declared expected reds are validated
- **Given** a wave task with ``_Expected-Red: `<test ID>` until T-NN_`` as a direct child
- **When** `devkit spec wave check` runs
- **Then** it passes when `T-NN` is a declared task of a strictly later wave, and fails with
  `SPEC_WAVE_GRAPH_INVALID` and exit code 1 when `T-NN` is undeclared, in the same or an earlier wave, the field is
  duplicated, or the value names no backticked test ID before `until T-NN`

### [AC-04] The recovery replay treats red like green
- **Given** a committed journal with a `red` entry for wave 1 followed by a lower-wave repair
- **When** the recovery script in `spec-orchestrate` `references/recovery.md` replays it
- **Then** the `red` entry is printed as release evidence with its introducing commit, the wave state is `red`, and a
  repair of a lower wave marks a later `red` or `green` wave `stale`

### [AC-05] Living Spec states the tiers, red handoff and resume
- **Given** `CAP-DLV-delivery-workflows`
- **When** `uv run devkit docs show CAP-DLV-delivery-workflows#tiered-wave-release`,
  `#declared-red-handoff` and `#resume-at-a-verified-commit` run
- **Then** each resolves with the rule text of `PROP-wave-verification-tiers-target`, no citation of the
  old rule ID (CAP-DLV-delivery-workflows#green-wave-release) remains, and `uv run devkit rules check` reports no
  violation for the targets of this spec

### [AC-06] Task graph and journal format document the new field and status
- **Given** `CAP-DLV-spec-bundles` §4.6 and §4.7 and `CAP-DLV-delivery-roles` §4.1
- **When** a reader looks up the task fields, heading grammar, item 4 and the `implementer` write scope
- **Then** they state the `_Expected-Red:` field, the `— red` heading refused on the final wave, the carried
  expected-failure list and the implementer's own probe subdirectory

### [AC-07] Size counts dependent waves only
- **Given** `CAP-DLV-proposal-planning`, the Backlog reference, the proposal template and the scaffolded comment
- **When** a planner reads the `size` bands
- **Then** they read `S` one wave with one leaf, `M` one wave, `L` two or three dependent waves, `XL` four or more,
  no band counts independent bundles, and the guidance tests pin that wording

### [AC-08] Design, operations and use case follow the red status
- **Given** `DESIGN-spec-wave-execution`, `OPS-spec-wave-recovery` and `UC-drive-development-to-integration`
- **When** a reader follows a retry or restart
- **Then** a `red` entry releases with its expected-failure list and goes stale like `green`, and the final wave
  completes only on `green`

### [AC-09] The wave procedure names the tiers and the closing confirmation
- **Given** the `spec-orchestrate` skill "Waves within one activity"
- **When** an orchestrator follows it
- **Then** it compares indirect outputs once per tool pattern, splits as finely as disjoint write scopes allow on the
  docs `orchestration` skill's base, runs the between-wave tier or the final complete set, carries the
  expected-failure list, may run frozen check leaves, records `green`, `red` or `held`, and confirms a current final
  `green` before the final change report; guidance tests pin each phrase

### [AC-10] Task authoring declares reds and orders migrations
- **Given** the `spec-tasks` skill "Opt-in waves"
- **When** a planner authors a wave graph
- **Then** it states the `_Expected-Red:` field, add-migrate-remove ordering with a merge when no order keeps
  repository rules green, final-wave placement of a final-check acceptance criterion, and finer splits; guidance
  tests pin each phrase

### [AC-11] Leaf briefs and worker contracts carry the new inputs
- **Given** the `spec-delegate` payload `implementer` row, the `implementer` role, the `development-worker`
  contract and `worker-records.md` "Recording a wave attempt"
- **When** a brief or a handoff is written
- **Then** the brief carries the expected-failure list (not to be fixed), a per-task probe subdirectory and
  `uv run --frozen`, the worker contract distinguishes the between-wave tier from the final complete set, and the
  attempt heading admits `— red` with item 4 carrying the list; guidance tests pin each phrase

### [AC-12] The final complete set passes
- **Given** the final tree of this spec
- **When** `just lint-check`, `just check`, `uv run --frozen devkit sync --check`, `uv run --frozen devkit generated
  check`, `uv run --frozen devkit rules check --ci --base 5808bdec9` and `just test-affected --base 5808bdec9` run
- **Then** each exits 0

## 5. Assumptions

- The `_Expected-Red:` field is a graph-only field: its presence opts a checklist into wave validation, like
  `_Depends-On:`, so a stray field cannot be silently ignored.
- The rule "Green wave release" is renamed **Tiered wave release** (the replacement intends a new name); every
  citation of the old rule ID is rewritten in this change. **Resume at a verified commit** and **Advisory execution
  estimate** keep their names and IDs.
- `docs/architecture/` restates only that the orchestrator runs combined exits and records the wave, which still
  holds per tier; no architecture sentence needs an edit.
- `CAP-HARN-agent-guidance` restates `CAP-DLV-proposal-planning#advisory-execution-estimate` as a "bundle/wave
  estimate"; that restatement becomes a wave estimate. Mentions of labels that "predate the bundle/wave bands"
  name a past event and stay.

## 6. Planning decisions

Evidence: historical Git `a5ea83657ba4ff535334341c327dfef066601a84:docs/proposals/PROP-wave-verification-tiers/envelopes/scout-01.yaml`
to `scout-03.yaml`, `MAT-wave-verification-tiers-moonshot`. Rule drafts and the full change list:
`PROP-wave-verification-tiers-target`. Decision record: `ADR-wave-check-tiers`.

- **Journal** (by: user): a third attempt status `— red`. `devkit spec wave check` accepts it and refuses it on the
  final declared wave; the recovery replay releases on it and stale-marks it like `green`; the closing step of the
  wave procedure refuses a final wave whose latest entry is not a current `green`. The expected-failure list is
  carried forward in item 4 of every handoff until each test clears. Committed entries stay valid.
- **Declared reds**: an optional task field `_Expected-Red: <test IDs> until T-NN`, validated by `devkit spec wave
  check`. It counts only when present at the breaking wave's recorded starting HEAD.
- **Red scope** (by: user): failing tests only. Add-migrate-remove ordering is the spec-tasks default for removals
  and moves, so lint, type and rule checks stay green at every boundary; when no order keeps repository rules
  passing, the waves merge (also answers `FB-wave-commit-refused-by-repo-wide-gate`).
- **Check tiers**: both tiers are defined by what the project declares. Between waves: the wave's declared exits,
  the carried expected-failure tests and the project's fast checks. Final: every declared exit; the final-wave
  tasks' exits together name the project's complete verification. The devkit example for changed e2e files is
  `git diff --name-only --no-renames --diff-filter=AMR <wave start>` plus `git ls-files --others
  --exclude-standard`, filtered to e2e test paths.
- **Case (b)**: the failing test file and the source it exercises are compared with every later `_Boundary:`;
  uncertain means it holds, and an appended wave re-evaluates each admission. The repair is a task appended to the
  final wave on the causing task's affected paths.
- **One wave**: a one-wave graph is its own final wave.
- **Lighter per-leaf procedure**: indirect-output analysis once per tool pattern; leaves use `uv run --frozen`
  (`FB-leaf-uv-run-relocks-reserved-lockfile`) and a private `<probe path>/<task ID>/` scratch
  (`FB-implementer-leaves-share-helper-scratch`); exploration goes to read-only scouts before dispatch; check runs
  may go to concurrent check leaves after writers stop, running only frozen or locked commands with their own output
  and cache paths, with the tree inspected again before the handoff commit.
- **Size**: the bundle notion goes; wave bands replace it. No relabel sweep.
- **Final-check acceptance criterion** (`FB-wave-graph-has-no-home-for-final-check-ac`): it belongs to a final-wave
  task whose `_Exit-Check:` names that check.
- **Orchestration base**: `SPEC-orchestration-guidance` has landed; `spec-orchestrate` step 3 cites the docs
  `orchestration` skill as its base and adds only the spec-specific split granularity.

## 7. Source feedback

- `FB-wave-commit-refused-by-repo-wide-gate`
- `FB-leaf-uv-run-relocks-reserved-lockfile`
- `FB-implementer-leaves-share-helper-scratch`
- `FB-wave-graph-has-no-home-for-final-check-ac`
