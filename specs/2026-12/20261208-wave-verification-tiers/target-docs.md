---
id: PROP-wave-verification-tiers-target
title: Living Spec targets for tiered wave verification and finer splits
proposal: SPEC-wave-verification-tiers
status: draft
created_at: 2026-12-08
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
  - file: docs/operations/OPS-spec-wave-recovery.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
---

# Living Spec targets for `SPEC-wave-verification-tiers`

Three rule replacements, one new rule and non-rule edits carry the change. The drafts follow the user's answers
in historical Git `a5ea83657ba4ff535334341c327dfef066601a84:docs/proposals/PROP-wave-verification-tiers/envelopes/answer-01.yaml`: a `red` attempt status, and a red handoff that admits failing tests only.
Evidence: historical Git `a5ea83657ba4ff535334341c327dfef066601a84:docs/proposals/PROP-wave-verification-tiers/envelopes/scout-01.yaml` to `scout-03.yaml`, `MAT-wave-verification-tiers-moonshot`.

## CAP-DLV-delivery-workflows

Replacement of rule CAP-DLV-delivery-workflows#green-wave-release (renamed; plain text since the old ID no longer resolves):

1. **Tiered wave release**: Replaces **Green wave release**. BEFORE releasing dependents, the orchestrator MUST
   inspect shared-tool outputs, run the wave's check tier on the final combined tree and commit the handoff with
   its verified source. For a non-final wave the tier is the wave's declared exits, every test on the carried
   expected-failure list, and the project's fast checks: lint, type checks, the unit and integration tests that
   the changes since the wave's starting HEAD affect (all of them where the project has no affected-test
   selection), and the e2e tests whose files the wave added, changed or renamed, tracked or untracked. For the final
   declared wave, which a one-wave graph also is, the tier is every declared exit of every wave, and the final-wave
   tasks' exits MUST together include the project's complete verification. Every final-tier check MUST pass.
   Identical commands run once in task order. A missing return, a skipped exit or a failing check that the
   **Declared red handoff** draft of this document does not admit holds the wave until repair and verification.
   BEFORE the final change report the orchestrator MUST confirm that the final wave's latest journal entry is a
   current `green` entry. The orchestrator MAY run check leaves concurrently after every writer stops; each runs
   only frozen or locked commands with its own output and cache paths, the orchestrator inspects the tree again
   after they return and before the handoff commit, records their results and decides the release. The worker
   writes one envelope for the entire turn.

New rule after **Tiered wave release**:

2. **Declared red handoff**: WHEN a non-final wave's tier fails only on tests, the orchestrator MAY release
   dependents with a `red` handoff when each failing test is either (a) declared, in `tasks.md` at the wave's
   recorded starting HEAD, in the `_Expected-Red:` field of the task that breaks it, naming a task of a later wave
   that clears it, or (b) outside every later wave: neither the test file nor the source it exercises lies in a
   later task's `_Boundary:`. When (b) is uncertain the test does not qualify; a wave appended later re-evaluates
   every case (b) admission against its boundaries. Each handoff MUST carry forward every admitted failure not yet
   cleared, by test ID with its case and clearing task, and the orchestrator MUST pass that list to the next wave's
   leaves, which MUST NOT fix a listed test unless their task clears it. A listed test that still fails at its
   clearing task's wave holds that wave. For each case (b) failure the orchestrator appends a repair task to the
   final wave whose boundary is the affected paths of the causing task and whose exit runs that test. A listed test
   that passes early leaves the list without a hold. Lint, type, rule, sync and generated-output failures always
   hold. A `red` entry is never recorded for the final declared wave.

Replacement of rule `CAP-DLV-delivery-workflows#resume-at-a-verified-commit`:

3. **Resume at a verified commit**: Replaces **Resume at a verified commit**. WHEN resuming from committed
   handoffs, the orchestrator MUST replay attempts in append order per wave. Only a later `green` or `red` entry
   for the same wave clears its hold, and a `red` entry releases with its listed expected failures. A repair entry
   invalidates earlier `green` and `red` entries of higher-numbered waves. Each stale prerequisite requires fresh
   checks and a committed `green` or `red` entry in order. For every active `green` or `red` entry at HEAD, the
   shared Markdown scanner must establish a unique first-parent commit introducing the intact entry. Missing,
   ambiguous or rewritten evidence holds dispatch. Inspect each subsequent commit and the net range, then index,
   worktree and untracked paths, and recheck changed prerequisites before release. `DESIGN-spec-wave-execution`
   owns the journal identity and recovery mechanism.
   Evidence: `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`.

Non-rule edit: rule `CAP-DLV-delivery-workflows#pre-dispatch-disjointness` stays; its known-tool-output comparison
is done once per tool invocation pattern, not repeated per leaf (stated in the `spec-orchestrate` skill, not the
rule).

## CAP-DLV-spec-bundles

Non-rule edits in §4.6 "Task graphs and handoffs":

- Field list: after "exactly one dependency field and one or more nonempty exit commands", add "and at most one
  optional `_Expected-Red:` field: one or more test IDs in backticks followed by `until T-NN`, naming a task of a
  strictly later wave". Example under Wave 1's T-01: ``- _Expected-Red: `tests/test_reader.py::test_old_api` until T-02_``.
- Exit commands: add "A non-final wave's exit commands stay within the between-wave tier
  (`CAP-DLV-delivery-workflows`); the project's complete verification goes on final-wave tasks. An acceptance
  criterion that only the final complete set proves belongs to a final-wave task, the owner of the output it covers
  when that task is in the final wave, whose exit command names that check; a verification-only task whose boundary
  is the Unit directory is reserved." (folds
  `FB-wave-graph-has-no-home-for-final-check-ac`)
- Heading grammar: "`— green` or `— held`" becomes "`— green`, `— red` or `— held`"; add "A `red` heading on the
  final declared wave is invalid."
- Item 4 "Remaining issues" becomes "Remaining issues, and every admitted expected failure not yet cleared, by test
  ID with its case (declared or recorded) and clearing task, carried forward from earlier handoffs." A `green` entry
  carries a nonempty list when earlier reds are not yet cleared and this wave added no failure; a `red` entry adds at
  least one.

Non-rule edit in §4.7 "Wave check": the validation paragraph adds "an `_Expected-Red:` field whose clearing task is
undeclared or not in a strictly later wave, and a `red` entry for the final declared wave, are graph defects"
(reported as `SPEC_WAVE_GRAPH_INVALID`; the error table row text is unchanged).

## CAP-DLV-proposal-planning

Replacement of rule `CAP-DLV-proposal-planning#advisory-execution-estimate`:

1. **Advisory execution estimate**: Replaces **Advisory execution estimate**. WHEN authoring or revising `size`,
   the author SHOULD use the four wave bands of §4.3. The estimate MUST NOT gate any lifecycle step: Planning entry,
   attach, every acceptance form, handoff, Development, review and integration behave the same at every size, and a
   legacy label stays as written until someone revises it. The Host or a planning worker MAY revise it on its own
   judgment; after handoff no size is recorded, and Development follows
   `CAP-DLV-delivery-workflows#an-estimate-never-gates-development` for a grown task graph
   (`ADR-execution-size-screening`).

Non-rule edit, `size` row of the frontmatter table: "counted in independent implementation bundles ... `XL` four or
more dependent waves, including a single serial migration." becomes "counted in dependent waves (waves whose
predecessors need verification), ignoring worker count, retries, review waits and capacity-driven
serialization and, beyond `S`, leaf count: `S` one wave with one leaf; `M` (scaffolded) one wave; `L` two or three dependent waves; `XL` four or
more dependent waves, including a single serial migration. The orchestrator chooses the leaf count. No command reads
it; spec-next orders by it."

## CAP-DLV-delivery-roles

Non-rule edit, §4.1 role table, `implementer` row, write-scope cell: "assigned literal paths in the activity
checkout" becomes "assigned literal paths, and its own ignored probe subdirectory named by the brief, in the activity
checkout" (folds `FB-implementer-leaves-share-helper-scratch`). The expected-failure list and `uv run --frozen` are
brief content, so they live in the bundle's payload row and role file only (folds
`FB-leaf-uv-run-relocks-reserved-lockfile`).

## DESIGN-spec-wave-execution

- Datasheet: add the `red` status beside `green` and `held`; identity stays (wave, attempt).
- "Two consumers, a retry and a restart": a `red` entry releases like `green` and is invalidated like `green` by a
  lower-wave repair; the final wave completes only on `green`.
- Update triggers: add `test_wave_reader.py` cases for `red`.

## OPS-spec-wave-recovery

- Routing table: a `red` prerequisite releases with its expected-failure list; a failure outside the list routes as
  a failed check.
- Normal-state observation: "the green is committed with its source before release" becomes "the `green` or `red`
  entry is committed with its source before release".

## UC-drive-development-to-integration

- Extension 2a: "commits a green handoff after the combined exits pass" becomes "commits a `green` or `red` handoff
  after the wave's check tier passes or fails only on admitted tests"; "Resume at step 3 once all waves are green"
  becomes "Resume at step 3 once the final wave is green".
- Scenario 34: the same two wording changes.

## Bundle and code changes (not Living Spec; for Development)

- `spec-orchestrate` `SKILL.md.jinja` "Waves within one activity": step 2 compares indirect outputs once per tool
  pattern; step 3 adds "split as finely as disjoint write scopes allow; delegate exploration to read-only scouts
  before dispatch and pass their findings in the briefs", citing the docs `orchestration` skill
  (landed through `SPEC-orchestration-guidance`) as its base and adding only the spec-specific parts;
  step 5 names the two tiers, the carried expected-failure list and concurrent check leaves (frozen or locked runs,
  own output and cache paths, tree re-inspected after they return); step 6 records `green`, `red` or `held`; a new closing step confirms a current final `green` (`devkit spec wave check` plus the
  replay) before the change report. Devkit example for the changed e2e files, in devkit docs only:
  `git diff --name-only --no-renames --diff-filter=AMR <wave start>` plus `git ls-files --others --exclude-standard`,
  filtered to e2e test paths. `references/recovery.md` script: `red` releases and is stale-marked like
  `green`; step 5 hold list unchanged otherwise.
- `spec-tasks` "Opt-in waves": the `_Expected-Red:` field, expand-migrate-contract ordering as the default for
  removals and moves (so lint, type and rule checks stay green; merge the waves when no order keeps repository rules
  passing), the final-check acceptance criterion placement, and "split as finely as disjoint scopes allow".
- `spec-delegate` `references/payload.md` `implementer` row and `roles/implementer.md`: expected-failure list
  (do not fix), `<probe path>/<task ID>/` scratch, `uv run --frozen` where `uv` is used.
- `development-worker.md.jinja` step 3: between-wave tier versus final complete set.
- `spec` `references/worker-records.md` "Recording a wave attempt": `red` heading and item 4 content.
- `spec` `references/backlog.md.jinja` size table, `templates/proposal.md` comment, `scaffold.py:336` size comment:
  wave bands.
- Code: `features/entrypoints/repositories/bundle.py` attempt regex (`red`) and final-wave refusal;
  `features/worker/services/wave_graph.py` `_Expected-Red:` field parse and validation; tests
  `test_wave_reader.py`, `test_wave_graph.py`, `test_wave_recovery.py`, `test_wave_dispatch_guidance.py`,
  `test_backlog_roles_guidance.py`, `test_role_contracts.py`.

## Unaffected owners

- `ADR-execution-size-screening`: its decision (size is advisory and gates nothing) stands; "bundle/wave estimate"
  in its outcome reads correctly for wave bands. `docs/decisions/` is excluded.
- `ADR-spec-worktree-orchestrator`: refined by `ADR-wave-check-tiers`, not superseded; the combined-exit clause
  still holds per tier.
- Integration, Host acceptance, the batch test run (`docs/development/ci-cd.md` post-landing `--tier e2e` and final
  verification) and CI are unchanged.
- `CAP-DLV-delivery-workflows#an-estimate-never-gates-development` already speaks in dependent waves.
