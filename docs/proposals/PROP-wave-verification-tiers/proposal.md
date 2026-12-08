---
id: PROP-wave-verification-tiers
title: Finer wave splits and tiered verification between waves
summary: Split waves as finely as disjoint write scopes allow, size proposals by waves only, and between waves run fast checks and only the e2e tests the wave added or changed, and allow a handoff to carry pre-declared or recorded failing tests to the next wave, with the final wave fully green.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-08
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-wave-verification-tiers] Finer wave splits and tiered verification between waves

## 1. Background & Hypothesis

`CAP-DLV-delivery-workflows#green-wave-release` (rule 22) requires the activity orchestrator to run every required
exit on the combined tree, and to hold dependents on any failing check, before it releases the next wave. In
practice the orchestrator runs the Unit's full declared check set between waves, including affected e2e tests and the
standalone distribution suite. On the first repository-wide runs with concurrent leaves (SPEC-remove-mcp,
SPEC-code-cleanup, 2026-12) the leaves of a wave finished quickly, but the fan-in step took most of the wall time:
a wave touching most packages selected a large affected e2e set (observed: `just test-affected --base <base> --tier
e2e` plus the distribution suite running for minutes between wave 1 and wave 2), so the activity felt serial.
Source: Host observation of the running processes in this session; durations not measured beyond that, unverified.

Requiring green at every boundary also forces plan shapes that cost more than they save. A change that is broken by
design between steps (moving a shared constant across packages in two waves, removing an API in one wave and its
last callers in the next) must either merge the waves or add a temporary shim, which the repository's no-shims
decision forbids.

Hypothesis: fast checks catch nearly all cross-wave breakage (imports, types, unit and integration contracts); e2e
coverage at the final wave keeps the same delivery guarantee, because integration and post-landing verification are
unchanged. Allowing a declared or recorded red handoff removes the shim-or-merge pressure without losing
traceability, as long as the final wave is fully green.

Agreed direction (user, 2026-12-08):

1. **Between waves**: lint, type checks and affected unit and integration tests. E2E runs only for the e2e tests the
   wave itself added or changed (running a new test is never skipped). The full affected e2e set and the standalone
   distribution suite run once, at the final wave.
2. **Red handoff**: a wave may hand off with failing tests only when (a) `tasks.md` declared them before dispatch,
   by test ID, as "red until T-xx", or (b) they lie outside every later wave's assigned paths and the handoff records
   their IDs. The handoff passes the list of expected failures to the next wave's leaves, which do not fix them.
3. **Final wave**: fully green on the complete check set before the final change report and integration; nothing
   else about integration, Host acceptance or the batch test run changes.
4. **Split finer** (user, 2026-12-08): the activity orchestrator splits a wave as finely as disjoint write scopes
   allow (a module or a few files per leaf is fine) and also delegates exploration and check runs to leaves, instead
   of stopping at natural coarse boundaries (package, backend/frontend/docs). Observed in SPEC-code-cleanup and
   SPEC-viewer-reduction: five and three leaves, one per package or layer; no guidance caps the count, but none asks
   for finer splits, and each leaf carries a fixed procedure cost (literal paths, output-collision comparison,
   post-run attribution) that rewards fewer leaves. The owner's lightweight `/orchestrate` skill (parallelize
   independent tasks, keep write scopes disjoint, delegate execution, keep conclusions) split more aggressively in
   practice; see PROP-orchestration-guidance for absorbing it.
5. **Size by waves only**: `size` stops counting independent bundles, which anchors planners to the `M` default of
   "two or three bundles". Proposed bands: `S` one wave with one leaf, `M` one wave, `L` two or three dependent
   waves, `XL` four or more dependent waves (including a single serial migration). Leaf count is left to the
   orchestrator.

## 2. Technical Spike Questions

- **Q1**: Where does a red handoff live in the journal? Options: a third attempt status (`### Wave N / attempt K —
  red`), or a `green` entry whose item 3/4 lists expected failures. The choice decides what `devkit spec wave check`
  validates and how recovery (rule 24, `DESIGN-spec-wave-execution`) treats a red entry when it replays.
- **Q2**: How does the orchestrator select "e2e tests the wave added or changed"? Candidate: the e2e test files in
  the wave's committed diff (`git diff --name-only <start>..<head>` filtered to the e2e tier), run directly, versus a
  `test-affected` option. Decide whether a project-neutral wording ("the e2e tests whose files the wave changed")
  suffices for the bundle, leaving the command to the project's declared checks.
- **Q3**: How does case (2b) prove "outside every later wave's assigned paths" for a failing test whose subject
  code is shared? Proposed: compare the failing test file and the source files it exercises against later
  `_Boundary:` paths; when unsure, it is not (2b) and holds.
- **Q5**: Which parts of the per-leaf procedure (waves steps 2 and 4: canonical path comparison, reserved outputs,
  union attribution) can be lighter for many small leaves without losing the outside-scope detection, so finer
  splits do not cost the orchestrator more context than they save?
- **Q6**: Does `CAP-DLV-proposal-planning#advisory-execution-estimate` keep any bundle notion after the size change,
  and do existing drafts' labels need relabeling?
- **Q4**: Does the final-wave full check need anything new when the plan has one wave? (Expected: no; a one-wave
  activity is its own final wave.)

## 3. Proposed Design & Impact

- **Living Spec**: amend `CAP-DLV-delivery-workflows#green-wave-release` (rule 22) to name the between-wave check
  tier and the final-wave full tier, and add the red-handoff conditions; adjust rule 24 (resume) for red entries;
  `CAP-DLV-spec-bundles` journal format (§4.6 handoff headings and items) if Q1 picks a new status;
  `DESIGN-spec-wave-execution` and `OPS-spec-wave-recovery` where they describe green release. A new ADR records the
  tiering and the red-handoff rule (it refines, not reverses, the green-release decision).
- **Bundle (`devkit-spec`, `spec` bundle)**: `spec-orchestrate` "Waves within one activity" steps 5 and 6,
  `references/recovery.md`, `spec-delegate` payload for `implementer` (pass the expected-failure list), and the
  `development-worker` contract where it lists the checks between waves.
- **Splitting and size**: `spec-orchestrate` "Waves within one activity" step 3 and the `development-worker` and
  `spec-tasks` guidance (split as finely as disjoint scopes allow; delegate exploration and checks);
  `CAP-DLV-proposal-planning#advisory-execution-estimate` and the size table in the `spec` skill's Backlog reference
  and the proposal template comment.
- **Code**: `devkit spec wave check` and the shared Markdown scanner only if Q1 adds a journal status; the recovery
  script in `recovery.md` likewise.
- **Unchanged**: integration gates, Host acceptance, the batch test run, CI, and final verification at
  `final-report`.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr wave-verification-tiers "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept wave-verification-tiers --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff wave-verification-tiers.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-wave-verification-tiers --discard deletes the Planning branch unmerged.
-->

## 5. Planning decisions

Evidence: `envelopes/scout-01.yaml` (journal, scanner, recovery), `scout-02.yaml` (check tiers, gate, leaf briefs),
`scout-03.yaml` (size text, per-leaf cost), `materials/20261208-wave-verification-tiers-moonshot.md`. Rule drafts
and the full change list: `target-docs.md`. Decision record: `PADR-wave-check-tiers`.

- **Q1 (journal)**: open to the user (question q1). Recommended: a third attempt status `— red`, because the wave
  reader then refuses a red final wave mechanically and the recovery replay can tell a release with known failures
  from a clean one. Cost: the attempt regex, a final-wave refusal, the recovery script and their tests.
- **Declared reds**: an optional task field `_Expected-Red: <test IDs> until T-NN`, validated by `devkit spec wave
  check` (the clearing task exists in a strictly later wave). Today unknown fields are silently ignored, so an
  unvalidated prose note could misname its task without notice.
- **Red scope**: open to the user (question q2). Recommended: failing tests only, with expand-migrate-contract
  ordering as the spec-tasks default for removals and moves. The commit gate runs rules and the sync check, never
  tests, so a red-test wave commits normally; red rule diagnostics would hit the gate as in
  `FB-wave-commit-refused-by-repo-wide-gate`. The ordering default also answers that feedback: order waves so each
  leaves repository-wide rules passing, and merge the waves when no order does.
- **Q2 (changed e2e)**: bundle wording is project-neutral, "the e2e tests whose files the wave added or changed";
  the devkit example is the wave's `git diff --name-only --diff-filter=AM <wave start>` filtered to e2e test files,
  run through the project's test command. `just test-affected --tier e2e` is a dependency-graph superset (the slow
  set observed) and stays in the final tier. The full tier's commands, including `just test-dist`, are named by the
  final-wave tasks' `_Exit-Check:`, not by the bundle.
- **Q3 (case b)**: the failing test file and the source it exercises are compared with every later `_Boundary:`;
  uncertain means not case (b) and holds. A case (b) failure is repaired inside the causing task's boundary before
  the final wave's report; that repair is disjoint from later waves by construction, so it may run beside them.
- **Q4 (one wave)**: a one-wave graph is its own final wave; nothing new.
- **Q5 (lighter per-leaf procedure)**: indirect-output analysis (waves step 2) is done once per tool pattern, not per
  leaf; leaves keep every write inside their literals through `uv run --frozen` (`FB-leaf-uv-run-relocks-reserved-lockfile`)
  and a private `<probe path>/<task ID>/` scratch (`FB-implementer-leaves-share-helper-scratch`), so step 4 union
  attribution stays one comparison per wave. Concurrent leaf writes already trigger one whole-spec `code-reviewer`
  regardless of leaf count, so finer splits add no review cost. Exploration goes to read-only scouts before dispatch
  and their findings into the briefs; check runs may go to concurrent read-only check leaves after writers stop.
- **Q6 (size)**: the bundle notion goes; wave bands replace it in `CAP-DLV-proposal-planning`, the Backlog
  reference, the proposal template and the scaffold comment, with their test pins. No relabel sweep: the two current
  proposals keep their labels (this one stays `L` under the current bands; under the new bands its one-wave plan
  would read `M`, which anyone may revise later). `ADR-execution-size-screening` stands unchanged.
- **Final-check acceptance criterion** (`FB-wave-graph-has-no-home-for-final-check-ac`): spec-tasks states that an
  acceptance criterion proven only by the final complete set belongs to the final-wave task owning the output it
  covers, whose `_Exit-Check:` names that check.
- **Sequencing with `PROP-orchestration-guidance`**: no hard dependency. Its branch so far changes only its own
  status; it will add a shared orchestrator stance cited by the spec procedures. This proposal's spec-orchestrate
  step 3 cites it as the shared stance when it has landed and otherwise states the split-finer sentence on its own;
  the expected overlap is one line in `spec-orchestrate`, resolved at merge. Default order: orchestration-guidance
  first; no user decision needed.
- **Unchanged**: integration gates, Host acceptance, the batch test run, CI, final verification at `final-report`.
