---
id: CAP-DLV-delivery-workflows
title: Delivery Workflows
summary: "SDD stages govern delivery, retention of human answers, approval and final verification. An activity orchestrator admits disjoint assignments in one spec checkout, verifies combined changes and releases dependents from committed wave handoffs."
area: delivery
status: active
created_at: 2026-10-13
usecases:
  - UC-route-development-intent
  - UC-plan-and-hand-off-a-proposal
  - UC-drive-development-to-integration
  - UC-handle-delivery-problems-and-exceptions
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-agt/src/devkit_agt/features/integration/cli.py
  - packages/devkit-development/src/devkit_spec/features/worker/cli/commands.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/git-operator.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/isolated-execution.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md
---

# [CAP-DLV-delivery-workflows] Delivery Workflows

## 1. Summary

The `development` bundle's `core` preset supplies three asset types.

- `kind = "workflow"` in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/`.
  The devkit engine evaluates one definition per `planning-depth` and `task-kind` combination
  (`CAP-DLV-workflow-orchestration`). Only definitions set stage order, checks, gates and returns.
- Five host-neutral `kind = "subagent"` contracts in
  `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/`.
  `devkit sync` projects these into each host's subagent directory (`CAP-DIST-agent-projections`).
- The `roles` document asset in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/`.

Scope: sdd
Applies: global/intent/documentation-drift

Scope: sdd
Applies: global/intent/root-cause

Scope: sdd
Applies: global/intent/change-value

Scope: sdd
Applies: global/intent/agent-autonomy

Scope: sdd
Applies: global/intent/recurring-decisions

Scope: sdd
Applies: global/intent/spec-history

## 2. Scope & Boundary

- **In-Scope**: five definitions (layout, anchor, stages, gates, entry, exit and declared checks, returns),
  `plan-accept`, `proposal-handoff` and `dev-integration` approvals, the ungated `exception` stage, required envelopes,
  review and reconcile `activity-effort`, wave dispatch, handoffs and recovery, optional UX review,
  Host-led branch and final verification.
- **Out-of-Scope**:
  - Role contracts, delegation boundaries and worker inspection (`CAP-DLV-delivery-roles`).
  - Definition evaluation, answer and envelope records and Unit binding (`devkit workflow`).
  - Spec bundle creation and binding (`CAP-DLV-spec-bundles`).
  - Proposal creation and cross-layout handoff (`CAP-DLV-proposal-planning`).
  - Effective approval, stage, Git and routing policy (`CAP-DLV-project-policy`).
  - Stage procedures (`spec*` skills), classification, depth changes and closes (`CAP-HARN-agent-guidance`).
  - Backlog (`CAP-DLV-backlog-and-milestones`).
- **Non-Goals**:
  - **Scope Excluded**: conditional stages. Each classification has one workflow. Changing depth adds a Unit,
    closes work or deletes a queued Backlog draft the user reclassifies as `session` at pickup
    (`ADR-delivery-classification`).
  - **Scope Excluded**: a Development direction gate. Executors choose within agreed intent and stop on a breach.
  - **Scope Excluded**: runner evaluation. Executors declare `class: runner` checks `lint-ci-clean` and `merged`
    with `--given` and follow the integration procedure for each unit.
  - **Scope Excluded**: runtime model routing. Distribution owns opt-in subagent model levels and shared project
    overrides (`CAP-DIST-agent-projections`). `activity-effort` sets review and verification depth.

## 3. Business Rules & Policies

1. **One definition per classification**: the workflow id is `sdd-<planning-depth>[-<task-kind>]`. `session` uses
   `sdd-session-feature` or `sdd-session-bugfix`, `spec` uses `sdd-spec-feature` or `sdd-spec-bugfix`, `proposal` uses
   `sdd-proposal` until handoff and then `sdd-spec-<task_kind>`. A team review is `proposal` depth plus PR policy, not
   a workflow. A behavior-preserving change across several areas, including a finding agreed in the `kit-code-sweep`
   skill's decision round (`CAP-DLV-maintenance-sweep`), takes the ordinary task kind and depth criteria and is
   normally `spec` depth with waves (`ADR-remove-overall-refactor`). The axes are not stored as fields: the Unit's
   kind and the bound workflow show them.
2. **Definitions are authoritative**: an executor MUST take stage order, checks, gates and returns from
   `devkit workflow show <id>` / `devkit workflow show --unit <dir>` and `devkit workflow next --unit <dir>`. The
   Markdown body of a definition keeps only rules the schema cannot express.
3. **Shared stages are identical**: a stage id used by several definitions MUST have the same exit checks, gate,
   role, isolation, skills and artifacts in each; `devkit workflow validate` with no arguments reports a difference
   as `SHARED_STAGE_MISMATCH`. Returns are each workflow's own.
4. **Gates are named `<activity>-<decision>`**: `plan-accept`, `proposal-handoff` and `dev-integration`; the `exception`
   stage belongs to no activity. Numbered gate names are not used.
5. **Decision boundaries and authority**: `plan-accept`, `proposal-handoff` and `dev-integration` independently allow
   `ask` (default) or `auto`. Report policy delegation as policy. Only explicit user decisions count as consent.
   `accept-plan --by user|policy` and `accept --direct --by user|policy` record acceptance and status together.
   `policy` requires `plan-accept=auto` on the retained base. Only `accept-plan` merges Planning.
   Neither route accepts Development results.
   Under `ask` the Host may combine acceptance and handoff in conversation before invoking the CLI. Verified local
   effects retain readiness, exact report, SHA, worktree and cleanup guards. Publication and host permissions stay
   separate. `workflow return` voids decision records and envelopes from that stage onward. Policy skips no checks.
6. **Explicit task authorization**: an explicit instruction MUST authorize the task's goal, scope, verification,
   `task-kind` and `planning-depth` before work starts. SDD workflows MUST NOT declare an intent approval gate or
   create intent approval records. Intent stage IDs, non-gate checks and return targets remain stable. Existing
   valid intent decisions remain inert history without migration. A handed-off spec retains only plan-accept as
   an acceptance audit record (`ADR-remove-plan-intent-gate`,
   `CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`).
7. **No Development direction gate**: Within agreed intent, record and use the recommended implementation choice.
   Report non-blocking improvements as feedback. A follow-up draft proposal is also allowed. Stop only for problems
   requiring a goal, scope or contract change or the following `high` review stops
   (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`, `ADR-review-loop`).
   - Record a `problem` in the run's `worker` envelope for a non-minor batch at cap, recurring P1 or disputed P1
     the reviewer reasserts after one more round with the implementer's counter-evidence. Include the dispute and evidence.
   - The worker records and ends. The Host chooses closure or recovery within authorized goal, scope and constraints,
     without a new gate. Closing a contested P1 requires evidence its failure condition does not apply under the agreed
     contract. Changing acceptance criteria or waiving agreed constraints needs the user's decision. Host-directed
     recovery gets one fresh round outside the cap, named by its `resolution` envelope.
   - Sessions report cap or recurrence handovers conversationally without integrating. The Host resolves contested P1s
     against the agreed contract. None of these stops uses `exception`. Development never returns to Planning.
8. **`dev-integration` is per integration unit** (one pull request): it has no exit checks of its own and is asked as
   soon as `integration-approval` is current, that is once the final change report holds. Under `auto` it passes only
   after the path's required review, reconciliation and checks pass, at every `activity-effort`, `low` included.
   Docs reflection and conflict resolution within the approved intent need no re-approval.
9. **Living Spec before `dev-integration`**: the Living Spec reflection, a resolved `reconcile.md` and
   `status: completed` of the anchor MUST be complete before the gate; an optional review feedback breakpoint between
   `review-refine` and `living-spec-draft` adds no stage, check or approval file. The reflection includes the owning root or namespace `reference/background/glossary.md`,
   where it exists, when the change introduces or renames a domain term (`spec-sync`, first step), and, when `spec.md`
   has a Screens section, each drafted screen written to `docs/behavior/ux/`, its step citations in the use cases and its
   register rows in the owning root or namespace `reference/background/ux-objects.md`, each a `reconcile.md` target (`ADR-ux-screens`).
   Reflection MUST include affected formal DOMAIN, DESIGN and OPS statements and source/detail/artifact maintenance
   in existing plan/reconcile bodies, with changed/deleted canonical and support paths as targets. Each responsibility
   has affected IDs, source identity, sole statement owner, action and evidence, or a bounded unaffected reason.
   The `reconcile.md` frontmatter indexes that body assessment: affected IDs per role in `related_designs`,
   `related_domains` or `related_operations`, or `formal_docs.<role>: "none: <reason>"`, which
   `RULE-reconcile-contract` requires when a commit newly resolves the record (`ADR-formal-document-review`).
   Core identity and role policy remain with `CAP-DOCS-document-model` and `CAP-DOCS-documentation-ownership`.
   Per-feature `spec-sync` reflects the core contract delta. The docs drift area of the separately invoked
   `kit-code-sweep` skill (`CAP-DLV-maintenance-sweep`) reviews accumulated drift; it adds no delivery stage
   or scheduler. Each mismatch needs the user's explicit disposition before corrections enter this workflow.
10. **Integration is a stage, not a persona**: its code authority is limited to conflict resolution and the
    verification that needs; its docs authority is the reflection the approved change requires. It re-verifies only
    what conflict resolution and docs reflection changed and does not restart code review.
11. **Exception stage**: every workflow has the out-of-band `exception` stage, entered on `exception-raised` and left
    on `exception-handled`, both `human` checks, without a gate. It distinguishes three failure kinds: retry cap
    exceeded, execution or tool failure, unresolved semantic conflict. A problem the Host handles itself never goes
    through it.
12. **Bugfix evidence order**: a reproduction precedes the fix. In `sdd-spec-bugfix` a `red` envelope
    (`checks.reproduced`) precedes a `green` envelope (`checks.resolved`, `checks.preserved`); in `sdd-session-bugfix`
    a failing reproduction test (`reproduce-session`) precedes the fix and the Red then Green evidence is in the
    session report. A compile, environment or test-setup failure unrelated to the defect is not reproduction evidence.
13. **A session has no unit and no artifacts**: `sdd-session-*` declare no layout and no stage or exit check that
    requires a Unit, envelope, spec, reconcile document or gate record file, at every `activity-effort`. They are not evaluated by `devkit workflow next`; the
    executor follows their stages from `devkit workflow show <id>` and reports the change, effort, review result,
    verification and remaining constraints in the final response or PR body. A session MAY author planned direction:
    add, edit or delete `[planned]` rules of capability and invariant documents, a `Replaces **<current name>**.`
    replacement included, and create or edit documents with frontmatter `status: planned`, when it changes no
    production code and, in a document of another status, nothing but `[planned]` rules. A planned rule in the `model` list of a model's manifest is excluded. WHEN the user gives an answer for later cases during a
    session, the session MAY add or widen an Intent record in a commit of its own, with an ADR only when
    independently required, whether or not production code changes. Removing a `[planned]` marker, an answer that supersedes an ADR or
    changes a current rule, any other lasting design record, a contract change and any other Living Spec change raise
    the depth to `spec` (`ADR-blueprint-held-direction`, `ADR-decision-context`).
14. **Proposal Planning ends at handoff** (`CAP-DLV-proposal-planning`): `sdd-proposal` declares no `next`
    candidates, because devkit's `devkit workflow handoff` rebinds a unit in place and refuses a candidate with
    another anchor (`HANDOFF_LAYOUT_MISMATCH`). Once `plan-accept` holds, `next` reports the unit complete
    (`[STAGE: - complete=yes]`, no `[HANDOFF]` line) and Development starts with `devkit spec proposal handoff <slug>`.
    An eligible draft may skip Planning by a **direct acceptance** (`ADR-proposal-acceptance`):
    Backlog work on the base checkout, under every pull-request policy, where the Host sweeps its own acceptance
    session at `collect-feedback` and records `plan-accept` with `devkit spec proposal accept <slug> --by user
    --direct --note "<reason>"`, without `reviewing`. It has no Planning branch, run, `activity-effort` or `worker` envelope; the
    stage schema is unchanged, and the request shows "Planning: skipped (direct acceptance)" where a Planning
    acceptance shows its effort record.
15. **`activity-effort` sets the review, never the floor**: WHEN concurrent emulated-host leaf writes contribute to
    a spec, the orchestrator MUST commission independent whole-spec `code-reviewer` review of the actual range
    even at `low`. Gates, exit checks and `required` policies hold at every effort.
    Review MUST compare formal responsibility assessments with the implementation diff and retained source identity,
    including composed artifact moves/transfers, ordinary links and obsolete source anchors. Source changes invalidate
    affected evidence. Documentation cannot excuse required mismatches. Only for additions or changes in `diff_scope`,
    `reconcile-reviewer` reports coverage by role contradicted by the diff (P1), new persisted format, identity
    derivation or ordering unstated by its owner (P2), new code lacking a documented trigger (P2) and new capability
    text restating mechanism (P3) (`ADR-formal-document-review`).

    - At `low` the author performs and records code self-review unless independent review is required above.
      Reconciliation still uses self-verification.
    - At `medium` Development requires an initial `code-reviewer` pass regardless of size and a separate
      `reconcile-reviewer` check. Only `medium` permits omitting that initial reconcile reviewer, and only if
      the implementer identifies all affected contracts and documents, directly demonstrates agreement
      with the actual diff and leaves no unresolved contract interpretation or cross-component impact.
      Cross-component means behavior or agent-facing text
      changed across packages, capability areas or a package and repository tooling. Exclude the change's own
      Living Spec reflection and reference updates elsewhere. Size alone never suffices. If omitting the reviewer,
      the implementer records self-check, omission reason and evidence in `reconcile-check`.
      The implementer verifies fixes and later changes and decides repeat calls based on scope growth, uncertain correctness and contract interpretation. Failed or
      stale initial calls do not count toward required review. Effort, stages and required policies stand (`ADR-review-loop`).
    - At `high` both Development reviewers and Planning critics use the bounded rounds below.

    The implementer always writes, fixes and resolves the Living Spec reflection and `reconcile.md`. Every effort
    verifies via `reconcile-check` at `living-spec-draft` exit. Fix findings in reconcile without reopening
    `review-refine`. Closing checks reverify the whole reflection and name the earlier check in `summary`.
    Repeat open and waived findings, giving waiver reasons. Cite resolved findings by earlier record.
    New findings stay open.
    Required contract mismatches cannot be waived. Use generic finding fields. `reverify --from` rejects reconcile-check.

    At every effort reviewers assign `severity` (`P1`, `P2`, `P3`) to every `review`, `reconcile-check` and
    `challenger` finding. `P1` means, respectively, contract or acceptance-criterion violation, missing or
    contradictory reflection, or failing or conflicting design. Implementers record severity unchanged.
    It affects no check (`CAP-DLV-workflow-envelopes`).

    High-effort rounds follow the `spec` skill's `references/review-loop.md` (`ADR-review-loop`).
    - Give each fresh reviewer prior findings, round diff scope and effort. Cover the whole change first,
      then all fixes since the preceding round.
    - Implementers fix each round's findings together. Waive P2 or P3 only with reasons. A P2 omission leaving
      purpose unmet or P2 result missing purpose requires a record under
      `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward`. Close with `reverify` or a new `reconcile-check`.
      Planning reverifies `challenger-NN` after each fold even at `medium`. Leave a disputed P1 open with
      counter-evidence and send the batch to the next round.
    - Stop on no findings or a batch of only minor fixes, each self-verified with reason and evidence.
      Each minor fix is a text-only or prescribed edit confined to the named location, without contract change,
      shown by test or diff.
      Never self-verify recurring findings or substitute self-checks for initial reviews, including reconciliation.
    - Start summaries with `round <N>;`. Each loop counts its own kind, excluding `reverify`. Cap at 3 rounds
      after the initial one. `devkit workflow return` within a segment cannot reset it. Count unmarked rounds in
      sequence only before the loop's first marker and only if an earlier `worker` envelope in that segment
      predates the marker and records `activity_effort: high`. Use the higher of marker and count. Folding user
      answers creates a batch in the same loop with at most one fresh round outside the cap. A Host-ordered
      re-plan after changed review criteria restarts at round 1 under the same recovery and fold rules.
    - A non-minor batch at cap or recurring P1 stops work (`CAP-DLV-delivery-workflows#no-development-direction-gate`).
      Reviewers prefix `issue` with `recurs:`, name the earlier finding and explain the shared failure condition
      when it persists or returns after an attempted or incomplete fix. A different remedy cannot make it new.
      A distinct defect introduced by a fix is new even with shared file, topic or cause. Severity, minor-fix
      and cap rules apply to both. Fix out-of-scope findings (`evidence` path absent from round diff) with the
      batch without counting recurrence. Route `challenger` findings whose `suggested_action` starts with
      `Decision needed:` outside the loop to `plan-accept`.

    Sessions use the same levels with reviewer messages only. When proposing `high` advise `spec` for new or
    changed contracts or document kinds, `proposal` for reversing accepted decisions. Planning at `low` runs
    questions only. At `medium` run one `challenger` pass and use a `scout` if direction needs evidence. At `high`
    compare at least two options, use a `scout` starting from `devkit docs refs <ID> --direction in` for each affected
    capability, invariant document and ADR, then run `challenger` rounds.

    `proposal.md` scaffolds advisory `planning_effort` and `dev_effort` (`low`, `medium` or `high`, default `medium`).
    Intake sets `planning_effort` to prefill Planning. Planning refines `dev_effort` before `plan-accept` for
    `handoff` to return and prefill Development. Always propose effort with reasons at activity start. Only
    `worker-NN.yaml` records confirmed run `activity-effort`, with override reasons in `summary`. The `plan-accept`
    request shows each Planning run's effort, refined `dev_effort`, support-role envelopes, names of required
    `challenger` or high-effort `scout` roles missing envelopes, each `challenger` round and closing `reverify`, and each
    `ux-review` round with open findings for the user to decide there.

    Optional pre-code UX review adds no stage or gate (`ADR-ux-screens`). An isolated read-only `ux-reviewer`
    runs `spec-ux-review` on screen drafts. Record at Planning `spike` or, after `spec.md` Screens and before
    planning, at `specify` before `spec-plan` or bugfix `characterize` before `plan-tasks`. Walk each linked
    use case's main scenario and extensions through screens. Score each screen 0, 1 or 2 on six rubric items
    with evidence below 2. Judge draft link-rule items manually outside the rubric. Findings have no severity
    or review loop. Allow at most two independent rounds per Unit. At `build-verify` the Development implementer
    closes the last with another `ux-review` envelope, marking all findings `resolved` or `waived` with reasons.
    Include fixes folded into `specify` or `characterize` drafts and implementation verification. Closure adds
    no independent round. Drafts cite an existing project-owned style or token source. If none exists and the change decides
    style, draft a shared project-owned source within agreed write scope. No fixed filename or seeded style file
    is required. For changed screens the effort table recommends one round at `medium` and `high`. A `session`
    applies `ux-writing` without rounds.
16. **Declared supersession severity**: WHEN a `challenger` finds that a Planning design conflicts with an accepted ADR
    or a rule of a capability or invariant document, it MUST grade the finding `P1` unless the proposal declares the
    change by a PADR with `supersedes` naming that ADR or a `Replaces` rule draft in `target-docs.md` naming that rule;
    for a declared supersession it MUST judge the planned transition (the proposal's edit set, rule drafts and PADRs),
    never the files Development has yet to write, grading `P1` where a changed clause, citation or consumer is left
    contradicting or undeclared, `P2` where the superseded decision's recorded drivers are left unanswered, and `P3`
    with a `suggested_action` starting `Decision needed:` where only the user's tradeoff choice remains.
    `packages/devkit-development/tests/integration/bundles/spec/test_effort_procedure.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/review-loop.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`
17. **Only the workers write to Git**: Within a delegated activity, read-only roles and the editing `implementer`
    MUST retain `x-git-actions: [read]` and MUST NOT stage or commit. The two activity workers retain
    `x-git-actions: [read, commit]`, write their own records and commit only on their activity branch. They MUST NOT
    push, merge, rebase, reset or amend. Only the activity orchestrator writes shared Unit records, updates
    checkboxes and commits waves. In direct mode the Host acts under its existing authority
    (`ADR-orchestration-workers`, `ADR-spec-worktree-orchestrator`).

18. **Record commits per actor turn**: WHEN another actor will read an executor's records (a worker return, a gate
    request, a review dispatch, integration preparation), the executor MUST have committed them with ordinary Git
    hooks; consecutive stage records of one actor turn MAY share one commit. The executor MUST commit code before a
    review reads it, a reproduction test before its fix, an `answer` record before its fold, a `resolution` with its
    fix, a wave handoff with its source, and its records after each independent `code-reviewer` or
    `reconcile-reviewer` return. Accompanying source and document changes, Planning returns, acceptance and decision
    transactions, the Living Spec reflection with its reconcile resolution and problem or emergency work keep their
    combined manual commits. For one fully authored envelope as the sole pending file, the executor MAY use
    `devkit workflow envelope commit --unit DIR --file envelopes/NAME.yaml` (`CAP-DLV-workflow-envelopes`); review,
    reverify, final-report and no-findings feedback envelopes are eligible after their associated work is committed.
    Evidence SHAs remain unchanged. Integration preparation follows record commit; a changed HEAD invalidates older
    preparation. A known Git, hook or signing failure uses same-file retry after fixing the cause, while uncertain
    effects require inspection. This adds no approval, push or merge authority. At feature `specify`, uncommitted
    Screens are reviewed against the last committed HEAD with an uncommitted-draft assumption. Findings are folded
    before `spec-plan` and `spec-tasks`; after `RULE-task-coverage` passes, spec, plan, tasks and associated UX review
    records share one ordinary manual commit. A review record is not detached while its reviewed spec remains
    uncommitted. Source guidance checks: `packages/devkit-development/tests/integration/bundles/spec/test_envelope_commit_guidance.py`
    and `packages/devkit-development/tests/integration/bundles/spec/test_feedback_guidance.py`.
19. **Planned direction is implemented only when scoped**: an executor MUST treat a `[planned]` rule or a document with
    `status: planned` as direction that new work stays compatible with, never as current behavior, and MUST implement it
    only when the current task's scope or acceptance criteria name that rule or document
    (`ADR-blueprint-held-direction`).
20. **Spec-sync settles planned direction in its targets**: WHEN `spec-sync` runs, the implementer MUST inspect every
    `[planned]` rule, `Replaces` replacements included, and every `status: planned` frontmatter in the documents its
    `reconcile.md` targets list, and for each one the change delivers remove the marker (deleting the replaced rule and
    renaming the replacement per `capability-writing`; a replacement that a model represents keeps its own name, and
    the citations of the old rule move to it) or set the status to `active`, recording the outcome in the
    `reconcile.md` body; one the change does not deliver stays as it is. For what `diff_scope` adds or changes,
    `reconcile-reviewer` MUST report as P2 a target's planned rule or document that the diff delivers but leaves marked
    (`ADR-blueprint-held-direction`).
21. **Pre-dispatch disjointness**: BEFORE dispatching a validated wave, the orchestrator MUST record the clean
    starting HEAD, index and literal assignments, and compare canonical scopes and known tool outputs across leaves
    and against reservations (`CAP-DLV-spec-bundles`). An escaping, intersecting or unbounded output holds
    dispatch. Narrow or serialize collisions and retain shared generation with the orchestrator.
22. **Inspect aggregate changes**: WHEN all writers stop, the orchestrator MUST account for each leaf return and
    compare HEAD, index, tracked changes, deletions, both rename endpoints and untracked paths against the starting
    state and the admitted union before running shared tools (`CAP-DLV-delivery-roles`).
23. **Tiered wave release**: BEFORE releasing dependents, the orchestrator MUST inspect shared-tool outputs, run the
    wave's check tier on the final combined tree and commit the handoff with its verified source. For a non-final
    wave the tier is the wave's declared exits, every test on the carried expected-failure list, and the project's
    fast checks: lint, type checks, the unit and integration tests that the changes since the wave's starting HEAD
    affect (all of them where the project has no affected-test selection), and the e2e tests whose files the wave
    added, changed or renamed, tracked or untracked. For the final declared wave, which a one-wave graph also is, the
    tier is every declared exit of every wave, and the final-wave tasks' exits MUST together include the project's
    complete verification. Every final-tier check MUST pass. Identical commands run once in task order. A missing
    return, a skipped exit or a failing check that `CAP-DLV-delivery-workflows#declared-red-handoff` does not admit
    holds the wave until repair and verification. BEFORE the final change report the orchestrator MUST confirm that
    the final wave's latest journal entry is a current `green` entry. The orchestrator MAY run check leaves
    concurrently after every writer stops; each runs only frozen or locked commands with its own output and cache
    paths, the orchestrator inspects the tree again after they return and before the handoff commit, records their
    results and decides the release. The worker writes one envelope for the entire turn.
24. **Declared red handoff**: WHEN a non-final wave's tier fails only on tests, the orchestrator MAY release
    dependents with a `red` handoff when each failing test is either (a) declared, in `tasks.md` at the wave's
    recorded starting HEAD, in the `_Expected-Red:` field of the task that breaks it, naming a task of a later wave
    that clears it, or (b) recorded: outside every later wave, neither the test file nor the source it exercises
    lying in a later task's `_Boundary:`. When (b) is uncertain the test does not qualify; a wave appended later re-evaluates
    every case (b) admission against its boundaries. Each handoff MUST carry forward every admitted failure not yet
    cleared, by test ID with its case and clearing task, and the orchestrator MUST pass that list to the next wave's
    leaves, which MUST NOT fix a listed test unless their task clears it. A listed test that still fails at its
    clearing task's wave holds that wave. For each case (b) failure the orchestrator appends a repair task to the
    final wave whose boundary is the affected paths of the causing task and whose exit runs that test. A listed test
    that passes early leaves the list without a hold. Lint, type, rule, sync and generated-output failures always
    hold. A `red` entry requires the wave to add at least one admitted failing test; a wave whose only failures are
    carried tests records `green` with the list. A `red` entry is never recorded for the final declared wave.
25. **Block unsafe turns**: IF an unexplained outside-scope change survives quiescence, THEN the orchestrator MUST
    preserve it, invalidate the wave checks and hold dependents. A blocked return reports the last committed HEAD,
    dirty paths and status of the sole problem envelope. Any emergency commit is limited to admitted paths and that
    envelope. The Host retains the worktree on `SPEC_WORKER_WORKTREE_DIRTY` and rejects committed outside paths on
    `SPEC_WORKER_SCOPE_OUTSIDE`. See `OPS-spec-wave-recovery`.
26. **Resume at a verified commit**: WHEN resuming from committed handoffs, the orchestrator MUST replay attempts
    in append order per wave. Only a later `green` or `red` entry for the same wave clears its hold, and a `red`
    entry releases with its listed expected failures. A repair entry invalidates earlier `green` and `red` entries of
    higher-numbered waves. Each stale prerequisite requires fresh checks and a committed `green` or `red` entry in
    order. For every active `green` or `red` entry at HEAD, the shared Markdown scanner must establish a unique
    first-parent commit introducing the intact entry. Missing, ambiguous or rewritten evidence holds dispatch.
    Inspect each subsequent commit and the net range, then index, worktree and untracked paths, and recheck changed
    prerequisites before release. `DESIGN-spec-wave-execution` owns the journal identity and recovery mechanism.
    Evidence: `packages/devkit-development/tests/integration/features/worker/test_wave_recovery.py`.
27. **Lens fan-out within one review pass**: WHEN commissioning `code-reviewer` at `review-refine`,
    `reconcile-reviewer` at `living-spec-draft` or `challenger` at Planning `spike`, the orchestrator MAY split
    the pass into concurrent read-only leaves of that role, choosing lenses and parallelism. Each leaf gets one
    named lens. Lenses MUST name their procedure items and together MUST cover all items. Each leaf MUST receive
    its lens and identical stage, `activity-effort`, `diff_scope` base and head, contracts, prior findings and
    evidence, and check results. Before dispatch the orchestrator reruns missing or stale checks. Leaves read results.
    The orchestrator MUST merge returns into one `review`, `reconcile-check` or `challenger` envelope and list every
    lens and its items in `assumptions`, even without findings.
    - The coordinator reads `.devkit/managed/essential/orchestration/review-lenses.md` directly, sharing only
      each leaf's brief. This pass's rules prevail.
    - One split counts as one pass and round. Splitting never advances `round <N>;`, caps, recurrence or recovery.
      Together leaves meet fresh-reviewer, whole-change and whole-batch requirements
      (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`). Any size, scope or effort
      allows a split or one whole-scope reviewer.
    - Combine findings only for identical violated contract, trigger and failure condition, even at one location.
      Keep the highest assigned severity and all evidence tagged by lens, including conflicts for contested-P1 handling.
      A clean lens cancels nothing. Preserve initial `recurs:` in `issue` and `Decision needed:` in `suggested_action`.
      Any evidence path in the round's diff puts the combined finding in scope.
    - Even zero findings require completed returns from every lens on the same range. On `needs_input`, report
      missing input and hold.
    - Range change, unconfirmed termination or invalid snapshot comparison voids the batch. Confirm termination,
      pin a new range and restart all lenses or one whole-scope reviewer. Only retry a leaf alone after addressing
      its failure, absence or timeout in a valid batch. Verify identical inputs and compare a fresh pair against the
      original starting snapshot (`CAP-DLV-delivery-roles`). Either failed comparison voids the batch. Serialize
      if needed and hold if required independent review is unavailable.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_fanout_guidance.py`.
28. **An estimate never gates Development**: WHEN a spec's verified task graph differs from the proposal's `size`
    estimate, including growth to four or more dependent waves, the orchestrator MUST continue without a hold
    (`CAP-DLV-proposal-planning#advisory-execution-estimate`) and MAY note the grown estimate in the plan-deviations
    item of the wave handoff. A changed goal or scope or a newly required direction still stops the work as a problem
    (`CAP-DLV-delivery-workflows#no-development-direction-gate`).
29. **Plan commitments verified at final review**: WHEN a `spec-review` at `review-refine` reviews a Unit that has
    `plan.md` and `tasks.md`, the reviewer MUST verify that every `plan.md` commitment and every checked task, as
    written before implementation started, is delivered in the diff or covered by a reason recorded in `plan.md`, a
    wave handoff's item 2 or an envelope's assumptions. The rule applies to every such review, the `low`-effort
    self-review included.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
30. **Handoff entries are claims**: WHEN a `spec-review` at `review-refine` reads `## Wave handoffs`, the reviewer
    MUST verify each recorded plan deviation, deferral and remaining issue against the final state instead of
    accepting the entry as evidence.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
31. **An omission quotes its purpose**: IF a `spec-review` finding reports a `plan.md` commitment or task as omitted
    without quoting the acceptance criterion, Living Spec contract, ADR or written `plan.md`, `tasks.md` or proposal
    rationale it leaves unmet, THEN the reviewer MUST grade it no higher than `P3`. A deferral still carried at
    final review without a disposing record (`CAP-DLV-delivery-workflows#owed-deliverables-carry-forward`) is not
    graded by this rule.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
32. **Disclosure never lowers a defect**: WHEN a `spec-review` finding reports a defect that a wave handoff,
    `plan.md` or an envelope records, the reviewer MUST grade it at the level it would carry unrecorded.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_effort_procedure.py`.
33. **Wave deviations recorded**: WHEN a wave omits, defers or substitutes a `plan.md` commitment or a task
    deliverable, the orchestrator MUST record it in that handoff's item 2.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
34. **Owed deliverables carry forward**: WHILE a deferred deliverable, or an omission whose quoted purpose is unmet,
    is neither cleared by a task nor disposed of by an `answer` entry, a `resolution` or a recorded follow-up
    feedback or draft proposal, the orchestrator MUST carry it in item 4 of every later handoff.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
35. **SDD task lifecycle**: WHILE the resolved task is SDD, the Host MUST apply its classified workflow through
    completion with every applicable check and approval under `CAP-DLV-delivery-workflows#one-definition-per-classification`.
36. **Adaptive task isolation**: WHILE the resolved task is Adaptive, the Host MUST keep it free of implicit
    SDD classification, Units, stages, approvals and envelopes.
37. **Context validation**: WHEN a guarded operation receives task context, it MUST validate the continuation
    through the shared resolver before mutation, including nested operations.
38. **Invalid context refusal**: IF resolution fails, THEN guarded operations MUST refuse before mutation with
    the same advisory as policy inspection.
39. **Inactive mutation**: IF the task resolves to Adaptive or context is absent under an Adaptive default,
    THEN guarded operations MUST refuse before mutation with `SPEC_LIFECYCLE_INACTIVE` (exit 2).
40. **Legacy SDD callers**: WHEN context is absent under an SDD default, guarded operations MUST retain their
    existing SDD checks and behavior.

41. **Cause before fix**: WHEN a bugfix has its reproduction, the implementer MUST confirm the cause with runtime
    evidence before writing the fix, or state in the `green` envelope or the session report what remains uncertain.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
42. **Fault repaired at its origin**: IF the state behind a defect should never exist, THEN the implementer MUST fix
    what produces it instead of guarding against it. Under `sdd-spec-bugfix`, such an origin outside the task's
    `_Boundary:` is repaired through a recorded scope extension when an adjacent, not denied file is enough and the
    characterized scope and contract stay unchanged, through a return to `characterize` when that scope changes, and
    otherwise becomes a problem for the Host.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
43. **Loosened checks verified**: WHEN a diff under `spec-review` loosens a check (a raised limit, a new exclusion, a
    disabled or downgraded rule, a suppression, a removed, skipped or weakened test), the reviewer MUST verify its
    reason and name the change in the envelope summary or session report, and report a loosening whose reason it cannot
    verify as a finding. The rule applies at every effort, and a split pass carries each named change into its merged
    summary.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`.
44. **Refuted changes reverted**: IF runtime evidence refutes a bugfix hypothesis, THEN the implementer MUST revert every
    change it motivated.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
45. **Matching faults follow scope**: WHEN a bugfix's cause is known, the implementer MUST search for the same fault
    elsewhere, fix matches inside the task's scope and report the others.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
46. **Purpose kept in the spec**: WHEN `spec-specify` rewrites a spec whose problem statement carries a purpose paragraph,
    the author MUST keep the paragraph's meaning at the start of the problem statement, with every `Assumed:` mark the
    user has not confirmed.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
47. **Result compared with the purpose**: WHEN a `spec-review` at `review-refine` reviews a Unit whose spec carries a
    purpose, the reviewer MUST compare the delivered result as a whole with it. A result that meets every criterion and
    misses the purpose is a finding at `P2`, disposed of only by a record that
    `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward` names.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
48. **One recorder for a lasting answer**: WHEN the user settles a choice for later cases, the run that folds it
    MUST record the answer once in Intent. For a recorded question the `answer` envelope names the Intent key
    and any required decision ID. Planning puts the complete draft and destination in `target-docs.md`.
    Development applies the carried draft even without a PADR. IF work is rejected, abandoned or otherwise
    dropped, THEN the same base commit MUST preserve each answer in Intent and any supporting ADR.
    The independent decision procedures still apply (`ADR-intent-sources`).
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worker-records.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-sync/SKILL.md`
    Evidence: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
49. **Change compared with the human decision**: WHEN a `challenger` reviews a design or a `spec-review` reviews a result,
    at every effort and depth, and the change newly requires, forbids, allows or stops delivering something, the reviewer
    MUST compare the state after the whole change with the last human decision in force behind that effect
    (`CAP-DOCS-documentation-ownership#protected-changes`). The previous version, a rule text that agents adapted and a
    choice that only a gate policy accepted do not count as that decision. An effect without such a decision is an ordinary
    choice (`CAP-DOCS-documentation-ownership#ordinary-choices`) and no finding.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
50. **Review fixes compared too**: WHEN a Planning turn ends or a fix closes a `spec-review` finding, the author MUST make the
    same comparison for the finished proposal or for the fix.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`
51. **Drift repaired without a question**: IF the comparison finds that the change would lose a decided outcome or freedom,
    THEN the author MUST restore it inside the agreed scope without asking the user. The user is asked only if the decision
    cannot be kept, should itself change, or the evidence leaves open which decision holds
    (`CAP-DOCS-documentation-ownership#unresolved-authority`). Drift that landed earlier outside the scope is recorded as a
    follow-up and prompts no question.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
52. **Decision readings in the spec**: WHEN rewriting an SDD spec, the author MUST verify before and after the rewrite
    that §4 preserves each applicable scenario ID and the contents of
    `CAP-DLV-proposal-planning#decision-readings-in-criteria` against the original in force.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
53. **Missing inputs**: IF a direct spec or incomplete transfer leaves a choice uncovered, THEN the spec author MUST
    discover its governing decisions and supply the same scenarios in §4 at `specify` or `characterize`.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`
54. **Reading and check by task**: WHEN planning an SDD Unit edit, the author MUST link each affected task,
    including a reproduction test, through its `_Requirements:` IDs to the original readings in `plan.md` §1
    and checks in §6.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-tasks/SKILL.md`

## 4. Interfaces & Data Contracts

### 4.1 Workflow Catalog

| Workflow | Classification | Layout (`work_dir` / `unit_path`) | Anchor | Gates |
| --- | --- | --- | --- | --- |
| `sdd-session-feature` | `session` × `feature` | none | none | `dev-integration` |
| `sdd-session-bugfix` | `session` × `bugfix` | none | none | `dev-integration` |
| `sdd-spec-feature` | `spec` × `feature` | `specs` / `{date:%Y-%m}/{date:%Y%m%d}-{slug}` | `spec.md` | `dev-integration` |
| `sdd-spec-bugfix` | `spec` × `bugfix` | `specs` / `{date:%Y-%m}/{date:%Y%m%d}-{slug}` | `spec.md` | `dev-integration` |
| `sdd-proposal` | `proposal` (either kind) | `docs/work/proposals` / `PROP-{slug}` | `proposal.md` | `plan-accept` |

Each definition with a unit sets its own `layout`, so spec bundles and proposal bundles live where the document model
expects them and `devkit workflow list` finds both. `schema_version` is `1` in every definition.

### 4.2 Stages

`devkit workflow show <id>` is the authoritative list; in order (gate in parentheses):

- **`sdd-session-feature`**: `intent-session`, `execute-verify`, `report-session`, `commit-session` (exit
  `lint-ci-clean`), `approval-session` (`dev-integration`), `merge` (exit `merged`).
- **`sdd-session-bugfix`**: `intent-session`, `reproduce-session`, then the stages of `sdd-session-feature` from
  `execute-verify` on.
- **`sdd-spec-feature`**: `intent`, `specify`, `build-verify`, `review-refine`, `living-spec-draft`,
  `collect-feedback`, `final-change-report`, `integration-approval` (`dev-integration`), `integrate`, `merge`.
- **`sdd-spec-bugfix`**: `intent`, `characterize`, `plan-tasks`, `reproduce`, `fix-verify`, then the
  stages of `sdd-spec-feature` from `review-refine` on.
- **`sdd-proposal`**: `intent-proposal` (exit `anchor-exists` only), `spike`, `collect-feedback`,
  `direction-handoff` (`plan-accept`), `handoff` (no exit check or return to Planning).
  Optional in the schema, `spike` never becomes current alone. Run it when direction needs evidence or effort
  requires a `challenger` (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`).
  Without exit checks it can show `[DONE]` before review. Only support-role envelopes at `spike` evidence that work.

Every workflow also has `exception`. Stage details of the spec-bundle workflows:

| Stage | Entry | Exit | Role / isolation | Skills |
| --- | --- | --- | --- | --- |
| `intent` | | `anchor-exists` | developer / none | `spec` |
| `specify` | `anchor-exists` | `file-exists(plan.md)`, `tasks-exists`, `not-skeleton(spec.md)`, `not-skeleton(plan.md)`, `not-skeleton(tasks.md)`, `lint-clean` | developer / none | `spec-specify`, `spec-plan`, `spec-tasks` |
| `characterize` (bugfix) | `anchor-exists` | `not-skeleton(spec.md)`, `lint-clean` | developer / none | `spec-specify` |
| `plan-tasks` (bugfix) | `not-skeleton(spec.md)` | `file-exists(plan.md)`, `tasks-exists`, `not-skeleton(plan.md)`, `not-skeleton(tasks.md)`, `lint-clean` | developer / none | `spec-plan`, `spec-tasks` |
| `reproduce` (bugfix) | `tasks-exists` | `envelope-check-pass(red reproduced)` | developer / none | `spec-specify` |
| `fix-verify` (bugfix) | `envelope-check-pass(red reproduced)` | `tasks-all-checked`, `envelope-check-pass(green resolved)`, `envelope-check-pass(green preserved)`, `lint-clean` | developer / none | `spec-specify` |
| `build-verify` | `tasks-exists` | `tasks-all-checked`, `lint-clean` | developer / none | |
| `review-refine` | `tasks-all-checked` | `envelope-review-passed` | code-reviewer / preferred | `spec-review`, `spec-delegate` |
| `living-spec-draft` | `envelope-review-passed` | `frontmatter(reconcile.md status resolved)`, `envelope-completed(reconcile-check)`, `anchor-status-completed` | reconcile-reviewer / preferred (verification only; implementer writes) | `spec-sync`, `spec-delegate` |
| `collect-feedback` | `frontmatter(reconcile.md status resolved)` | `envelope-check-pass(feedback swept)` | developer / none | `spec-feedback` |
| `final-change-report` | `envelope-check-pass(feedback swept)` | `envelope-check-pass(final-report tests)`, `envelope-check-pass(final-report build)`, `envelope-check-pass(final-report lint)` | developer / none | `spec` |
| `integration-approval` | the three final-report checks | none | developer / none | `spec` |
| `integrate` | the three final-report checks | `frontmatter(reconcile.md status resolved)`, `anchor-status-completed`, `lint-ci-clean` | developer / none | `spec-integrate` |
| `merge` | `lint-ci-clean` | `merged` | `-` / none | |
| `exception` | `exception-raised` | `exception-handled` | developer / none | `spec` |

Proposal `collect-feedback` enters on `anchor-exists` and shares Development's exit, gate, role, isolation,
skills and artifacts. The proposal holds feedback files and sweep envelopes without a spec or reconcile record.
The executor sweeps before every Planning return, questions included, following §4.5 for `feedback` and `worker`
records. The executor validates coverage because latest-envelope checks cannot establish run freshness.

- Stage off writes no envelope. Requested-only writes policy-skip PASS. Zero observations pass.
  Incomplete coverage records FAIL with its gap.
- Rejection starts no agent, uses the last recorded coverage/skip/gap and moves open feedback in its own base
  commit (`CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`).
- Direct acceptance has no Planning run. Under the same policy the Host sweeps the acceptance session before
  `devkit spec proposal accept --direct`. Session reclassification preserves open feedback in the draft deletion commit.
- Handoff drops Planning envelopes. Development sweeps separately.

At `sdd-proposal` `spike`, delegate to `scout` (isolation `preferred`, skill `spec-delegate`), write in proposal
`materials/` and record `scout` and `challenger` returns as envelopes. Session `report-session` runs `spec-review`
and, unless `collect-feedback` is off, `spec-feedback`. It skips `spec-sync` because sessions have no reconcile record.

### 4.3 Gates

| Gate | Stage(s) | Approval key (`[workflow.approvals]`) |
| --- | --- | --- |
| `plan-accept` | `direction-handoff` | `ask` or `auto` |
| `proposal-handoff` | none: `devkit spec proposal accept-plan --mode accept_and_handoff` and `devkit spec proposal handoff --effort` read it | `ask` or `auto` |
| `dev-integration` | `integration-approval`, `approval-session` | `dev-integration` (`ask` or `auto`) |

For a waiting user gate, `devkit workflow next` prints `[WAITING: human gate:<gate>]` with
`[REQUEST: id=gate:<gate> ...]`. `--given <gate>` applies for one run.

- After Planning use `devkit spec proposal accept-plan <slug> --by user --mode accept_only|accept_and_handoff`.
  Direct acceptance uses `accept <slug> --by user --direct --note <reason>`. Decline `plan-accept` with
  `--action decline --by user --note "<reason>"`.
- Each `dev-integration` definition sets `gates: {dev-integration: {answer: given}}`, ending `[REQUEST]` with
  `answer=given`. After approval supply `--given dev-integration` on every later `next`. A change objection
  follows the stage return path. With `dev-integration = "auto"` the stage never stays current. Every report
  cites the policy pass from `next`, `[GATE_PASSED: dev-integration stage=integration-approval policy=auto source=policy]` (JSON `passed_gates`).
- `gates.<gate>.policies` admits `ask` or `auto` for `plan-accept` and `dev-integration`. Other values stop
  every workflow command evaluating the Unit with `WORKFLOW_GATE_POLICY`. Workflow commands ignore the stageless
  `proposal-handoff`. `devkit spec policy` and spec commands reading approvals reject other values at any of
  the three boundaries with `SPEC_CONFIG_INVALID` (`CAP-DLV-project-policy`).
- `direction-handoff` exits on `frontmatter(proposal.md status reviewing|accepted)`. Only proposals in review
  or drafts directly accepted (`status: accepted`) get `plan-accept` requests. Other drafts and legacy rejections
  get none. With `plan-accept = "auto"` the gate passes by policy and `handoff` has no exit. After the sweep,
  `next` shows `[STAGE: - complete=yes]` even before acceptance of a `reviewing` proposal. Record that Planning
  run's `worker` at `direction-handoff`, never `handoff` or `-` (the `spec` skill's `worker-records.md`).
  Open questions there hold `plan-accept`. Composed acceptance refuses with `SPEC_PROPOSAL_APPROVAL_NOT_READY`,
  leaving no acceptance or handoff effect.

### 4.4 Checks

| Check | Class | Meaning |
| --- | --- | --- |
| `anchor-exists` | devkit | `file-exists(spec.md)` under the spec layout, `file-exists(proposal.md)` under the proposal layout. |
| `file-exists(plan.md)` | devkit | The bundle has `plan.md`. |
| `tasks-exists`, `tasks-all-checked` | devkit | `tasks.md` exists / every task is checked. |
| `not-skeleton(<file>)` | devkit | The file no longer carries `<!-- devkit:skeleton -->` (`CAP-DLV-spec-bundles`). |
| `lint-clean` | devkit | `devkit rules` (linter phase) passes on the unit's files. |
| `frontmatter(<file> <key> <value>)` | devkit | A frontmatter value, e.g. `frontmatter(reconcile.md status resolved)`. |
| `anchor-status-completed` | devkit | The anchor has `status: completed`. |
| `envelope-review-passed` | devkit | The latest review round passed (review, then reverify). |
| `envelope-check-pass(<kind> <key>)` | devkit | The latest envelope of the kind has `checks.<key>` starting with `PASS`. |
| `lint-ci-clean` | declared `runner` | `devkit rules check --ci --base <ref>` passes on the committed head; the Developer runs it after the commit and CI re-runs it. |
| `merged` | declared `runner` | The integration unit is merged into the base branch. |
| `exception-raised`, `exception-handled` | declared `human` | A retry cap, tool failure or unresolved semantic conflict was raised / its cause was handled by the user. |

Runner checks are never evaluated by `next`; they are declared with `--given lint-ci-clean` / `--given merged` once
CI and the merge (or the local cumulative check) report. `revision-ancestor(red green)` is
available to a project that wants stricter bugfix ordering.

### 4.5 Envelopes

Use `devkit workflow envelope` commands to write and validate Unit `envelopes/` files
(`CAP-DLV-workflow-envelopes`). Malformed files satisfy no check. Sessions write none.

| Kind | File | Written by |
| --- | --- | --- |
| `review`, `reverify` | `envelopes/review-NN.yaml`, `envelopes/reverify-NN.yaml` | Reviewing executor. Reverify closes review or Planning `challenger` rounds (`--from envelopes/challenger-NN.yaml`, `review: challenger-NN.yaml`). |
| `red` | `envelopes/red-NN.yaml` (`checks.reproduced`) | the implementer |
| `green` | `envelopes/green-NN.yaml` (`checks.resolved`, `checks.preserved`) | the implementer |
| `feedback` | Proposal or spec Unit `envelopes/feedback-NN.yaml` (`checks.swept`) | Executor. In Planning write on first return, observations, incomplete coverage or if the latest `feedback` is non-PASS. On later enabled sweeps completing without observations record the check `swept=PASS recorded=0` on the single `worker` envelope. |
| `final-report` | `envelopes/final-report-NN.yaml` (`checks.tests`, `build`, `lint`) | the implementer |
| `challenger`, `scout` | role returns | the caller, from the role's fields; a `challenger` round is closed by a `reverify` |
| `ux-review` | `envelopes/ux-review-NN.yaml` at `spike`, `specify` or `characterize`. No check, severity or review loop. | Caller records `ux-reviewer` fields (at most two rounds). At `build-verify` the implementer closes the last with another `ux-review` marking findings `resolved` or `waived`, including draft fixes. Closure adds no independent round. |
| `reconcile-check` | `living-spec-draft` exit `envelope-completed(reconcile-check)` | Implementer records `reconcile-reviewer` fields at `medium`/`high`, self-check at `low` or permitted self-verification of initial `medium` check or minor `high` fixes (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`). Identify verifier, evidence, any initial omission reason and `round <N>;` at `high`. |
| `worker` | one run's result, exactly one per run: the applied `activity-effort`, the run's `questions` (status `needs_input`) and its `problem` (`cause`, `attempts`, `recovery`; `failed` requires it) | the run itself: a worker, the Host in `direct`, or the Host for a range it blocks |
| `answer` | the rewritten answers to a run's questions (`answers_to: worker-NN.yaml`), one decision per question, and the run's `assumptions` the user settled (`settles`, by 1-based position; an answer may hold settles alone) | the run that processes them, first, in a commit of its own |
| `resolution` | the fix of a run's problem (`resolves: worker-NN.yaml`, `summary`) | whoever actually fixed it, with the fix |

A `worker` problem without a matching `resolution` blocks the Unit. A question without an `answer` leaves it waiting.
Both hold every gate regardless of source. Host local approval and PR merge require `devkit workflow envelope check --format json`
to report `"blocked": false` and no `pending_questions`. `devkit workflow answer` refuses unanswered `choose`
requests (`question:worker-NN.<id>`, `answer=envelope`). See `ADR-orchestration-workers` for formats and roles.

A role returns `status` (`completed`, `needs_input`, `failed`), `summary`, `findings` (`issue`, `evidence`,
`failure_condition`, `suggested_action`, and `severity` `P1`, `P2` or `P3` on every `review`, `reconcile-check` and
`challenger` finding, `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`), `assumptions`,
`unverified_areas`, `checks` and `diff_scope`. Docs impact has no envelope key: it lives in `reconcile.md`.

### 4.6 Role Contracts

`CAP-DLV-delivery-roles` owns the five subagent contracts and the `roles` role files (§4.1), reusable lifecycle executor (§4.1.1), one-shot activity
workers (§4.1.2) and worker-result inspection (§4.2). Stage assignments and review effort remain defined here.

### 4.7 Executor Commands (devkit)

| Command | Use |
| --- | --- |
| `devkit workflow next --unit <dir> [--given <check>]...` | Current stage, unmet checks, `[NEXT_SKILL]`, `[WAITING]`, `[DELEGATE]`, `[SKIPPED]`. |
| `devkit workflow show <id>` / `--unit <dir>` | Render a definition. |
| `devkit workflow answer --unit <dir> --request gate:<gate> --action accept\|decline --by user` | Record a custom gate decision, or decline `plan-accept`. |
| `devkit spec proposal accept <slug> --by user\|policy --direct --note <reason> [--check]` | Record a direct acceptance of an eligible draft, or repair an accepted proposal without its record, on the base (`CAP-DLV-proposal-planning`). |
| `devkit spec proposal accept-plan <slug> --by user\|policy --mode accept_only\|accept_and_handoff [--effort <effort>]` | The Host accepts a reviewed Planning branch and integrates and cleans up `plan-<slug>`, with `accept_and_handoff` also preparing the handoff, left not started (`CAP-DLV-proposal-acceptance`). |
| `devkit workflow return --unit <dir> --to <stage>` | Go back within the activity; voids later approvals and earlier envelopes of those stages. |
| `devkit workflow bind --unit <dir> --workflow <id>` | Bind an unbound unit, or change its workflow. |
| `devkit workflow validate` | Validate definitions; `SHARED_STAGE_MISMATCH` across definitions. |
| `devkit workflow list` | List units of every layout. |
| `devkit workflow envelope worker\|answer\|resolution --unit <dir> ...` | A run's record (`--stage` and `--effort` always; `--scope-extensions-file`, `--questions-file`, `--problem`, `--tried`, `--recovery`), its answers (`--answers-to`, `--answers-file`, `--settle`) or a fix (`--resolves`). |
| `devkit workflow envelope check --unit <dir> [--format json]` | Malformed envelopes and the hold: `[BLOCKED]`, `[PENDING_QUESTION]`; `blocked`, `problems`, `pending_questions` in JSON. |
| `devkit worktree start <branch> [--no-worktree \| --existing-branch <branch> --unit <dir>]` | Start `plan-<slug>` or `dev-<slug>` in a worktree or the current checkout, or continue an existing branch after devkit-development's attach check (a `plan-` attach refuses a rejected or `needs_decompose` proposal). |
| `devkit worktree finish <branch>` | Clean up a branch the base already contains: remove the worktree, delete the branch when `delete_branch=yes`, and run the post-finish extension; no fetch or push. `devkit integration integrate <branch> --route local` lands a branch; `--merge` refuses with `WORKTREE_MERGE_RETIRED`. |
| `devkit worktree status --stale` | Activity branches idle beyond `[worktree] stale_after`; also warned by `devkit rules check -p hygiene`. |

### 4.8 Branch verification and final landed verification

1. **Branch checks.** Before approval the Host MUST run required source runtime tests, lint/types, rules and
   workflow/envelope checks. Unresolved problems, pending questions or incomplete stage evidence block integration
   here. Generic integration parses none of these records.
2. **Final verification.** After confirmed Git landing and scoped cleanup, the Host MUST sync the target environment
   from landed dependency declarations and start fresh processes. Sync bundles, run `devkit generated check`,
   regenerate stale tracked artifacts and commit regeneration before required final tests, lint/types and
   governance checks at the resulting HEAD.
3. **Completion evidence.** Before declaring delivery complete the Host MUST report checked HEAD, commands and
   results. Merge CLI success with `verification=pending` proves no external checks. If HEAD moves, inspect
   added changes and refresh affected checks.
4. **Recovery.** IF setup, imports or final checks fail, THEN delivery MUST remain unfinished. The Host repairs the target
   in scope and rechecks without merge replay or automatic rollback. Feedback alone cannot close the work.
   Direct project tests can diagnose a broken wrapper. Required rule/workflow checks still need the tool repaired.
5. **Batching.** The Host MUST save the target SHA before the first merge and use it for final affected-test selection.
   Never compare main to itself. Preserve full fallback and required frontend checks. An orchestrated batch MAY
   run final checks once after all selected merges and in-scope repairs. Every landed unit awaits a passing combined HEAD.
6. **Acceptance.** Proposal acceptance retains direction eligibility and explicit authority. Composed acceptance
   yields before handoff. The Host verifies the accepted landing and invokes handoff in a fresh process with
   unchanged authorized scope, mode and effort (`CAP-DLV-proposal-planning`).

`spec-plan`, `spec-review` and `spec-integrate` follow consumer repository checks. Reviewers reuse valid results
and run missing or stale checks. Nightly and release CI remain a backstop.

In orchestrated mode the Host MUST own post-integration asynchronous launch, collection, cleanup and final
integrated coverage. Development workers MUST synchronously run required native checks, including necessary
selective E2E, in their assigned worktree and return source-specific evidence. Worker payloads MUST NOT inherit
the Host exec lifecycle. Common completion guidance routes only the Host there after landing. Direct/session work
keeps native verification. Actor and task determine ownership. The executor CLI restricts neither role nor cwd
(`ADR-verification-execution-ownership`).

Before asynchronous verification, the Host inspects repository docs, scripts, runner configuration and CI. Identify required
commands and independently runnable groups. Verify what stays synchronous, what it excludes and what runs
asynchronously, preserving all required coverage. If groups are unclear or inseparable, keep required commands
synchronous. Directory names and test labels prove neither E2E existence, cost nor independent execution.
Duplicating E2E under overlapping broad commands proves no blocking reduction. Consumers need no E2E tier.
Guidance creates no empty coverage and never restructures verification automatically. Devkit's selectors illustrate its own adoption.

With independent groups, keep the established synchronous checks. Selected required E2E MAY use
`CAP-HARN-isolated-execution` during independent work. The source `spec-orchestrate` skill SHOULD start with one
outstanding isolated E2E run after synchronous checks and preserve full fallback. This count is advisory.
Launch native argv at fixed SHA A, background one `exec wait --clean` through the tool, continue independent work
and collect the result. `wait --clean` observes and performs eligible cleanup. Keep tool notification limits, default
retention and separate execution/cleanup outcomes explicit. Tools deliver notifications. The Host accepts results.
The Git operator executes Git only.

The Host records baseline B, tested A and outstanding coverage. WHILE main advances, the Host MUST retain the
earliest uncovered interval including generated repairs and MUST NOT credit A's pass to descendant C. Completion
requires synchronous results at current landed HEAD and required E2E passing there or an explicit empty E2E
selection across the entire uncovered interval. On detecting failure or unknown status, hold further merges
and prioritize repair without merge replay or automatic rollback (`ADR-isolated-test-runs`).

Actual Host and worker compliance is Review only. The merge CLI cannot enforce external checks
(`ADR-post-merge-verification`). Source tests cover launch, work and collection order.
`packages/devkit-development/tests/integration/bundles/spec/test_isolated_execution_guidance.py` checks
rendered instructions and worker projections. `packages/devkit-development/tests/integration/bundles/spec/test_moved_target_guidance.py`
checks the landing sequence.

## Source feedback at completion

Only open feedback needs action (`ADR-feedback-lifecycle-ledger`). Promotion transfers tracking to identified
follow-up work. Resolution closes a verified direct fix without promotion. Both are terminal. Keep source FB IDs
and scope through task entry, handoff and drafting. Terminal references require no disposition or re-verification
and authorize no implicit source writes. Finishing follow-up work never converts promotion to resolution.

`CAP-DLV-project-policy` (Feedback capture policy) owns pre-recording lookup. The user-invoked
`feedback-consolidation` playbook deletes or consolidates terminal feedback per `CAP-HARN-agent-guidance`.
Record recurrence after deletion as a fresh observation. Git retains originals (`ADR-feedback-lifecycle-ledger`).

Review only explicit open direct-fix sources against implementation and verification. Record outcomes at
`living-spec-draft` in `reconcile.md` or report them at `report-session` before commit without another artifact.
Include evidence for resolutions. Incomplete or unverified fixes stay open. Include source updates in task/delegation
boundaries or leave dispositions to the Host. If later changes invalidate evidence, recheck only this task's new
resolutions. Capture settings and collect-feedback policy cannot remove this duty. It adds no gate or integration authority.

To start Development under `ask`, the Host presents the accepted proposal, current report and worktree/setup
effects and obtains conversational approval before `devkit spec proposal handoff`. Under `auto` the command reads
retained base policy and uses declared `dev_effort`. It returns selected effort as run input for the worker
envelope to record. Final integration remains separately gated.

## Shared document context

SDD guidance MUST load `devkit get-context docs` before using document contracts. The docs bundle owns shared
authoring instructions and templates; spec retains lifecycle gates, immutable decision supersession and completed
spec preservation. Installing devkit-development auto-selects docs. Select the paired assets explicitly with `devkit add development`. Explicitly removing docs requires
`devkit add docs` to restore the supported SDD selection (`ADR-document-system`).


## Adaptive development applicability

Spec creation, proposal creation or extension, PADR creation, direct acceptance (including eligibility),
Planning acceptance and handoff accept a single optional `--task-context JSON` or public keyword
`task_context: str | None = None`. This is a `mode=continue` request to
`CAP-DIST-sync-and-transactions#task-continuity`. Check configuration before resolving a continuation. Preserve raw input through
duplicate-key validation. Malformed input or `mode=new` yields `ARGUMENT_INVALID`. An unresolved
continuation yields `TASK_APPROACH_UNRESOLVED`. Public operations raise the advisory. CLI refusals exit 2.

For identified work always supply the continuation, even under SDD. Check each participating checkout
before its first effect. Preserve files, index, refs, worktrees, scope records and approval history on
preflight refusal. A continuation grants no authority. Recover the original evidence before retrying live work.
Only a separate new request may select SDD afresh. Generic workflows, read-only inspection, document lookup
and independent checks remain available.

The installed attachment extension leaves generic non-SDD Units to generic validation in adaptive development and preserves
its SDD checks for explicitly SDD-bound Units. Scoped cleanup retains its no-bundle default; adaptive development may retain
cleanup for concretely recorded SDD ownership. Mode changes grant no broader cleanup authority.
